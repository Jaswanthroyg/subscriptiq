from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.organizations.services import create_organization

from .models import Customer


class CustomerIsolationTests(APITestCase):
    def setUp(self):
        self.alice = User.objects.create_user(
            email="alice@test.com", full_name="Alice", password="StrongPass#123"
        )
        self.bob = User.objects.create_user(
            email="bob@test.com", full_name="Bob", password="StrongPass#123"
        )
        self.fitzone = create_organization(self.alice, "FitZone")
        self.academy = create_organization(self.bob, "CodeAcademy")

        self.fit_customer = Customer.objects.create(
            organization=self.fitzone, name="Ravi", email="ravi@test.com"
        )
        self.academy_customer = Customer.objects.create(
            organization=self.academy, name="Sita", email="sita@test.com"
        )

    def url(self, org, pk=None):
        base = f"/api/orgs/{org.slug}/customers/"
        return f"{base}{pk}/" if pk else base

    def test_unauthenticated_gets_401(self):
        response = self.client.get(self.url(self.fitzone))
        self.assertEqual(response.status_code, 401)

    def test_member_sees_only_own_org_customers(self):
        self.client.force_authenticate(self.alice)
        response = self.client.get(self.url(self.fitzone))
        self.assertEqual(response.status_code, 200)
        self.assertEqual([c["name"] for c in response.data], ["Ravi"])

    def test_non_member_cannot_list_other_org(self):
        self.client.force_authenticate(self.alice)
        response = self.client.get(self.url(self.academy))
        self.assertEqual(response.status_code, 404)

    def test_non_member_cannot_create_in_other_org(self):
        self.client.force_authenticate(self.alice)
        response = self.client.post(
            self.url(self.academy), {"name": "Hacker", "email": "h@test.com"}
        )
        self.assertEqual(response.status_code, 404)
        self.assertFalse(Customer.objects.filter(name="Hacker").exists())

    def test_cannot_read_other_org_customer_via_own_org_url(self):
        # Alice uses HER org URL but Bob's customer id
        self.client.force_authenticate(self.alice)
        response = self.client.get(self.url(self.fitzone, self.academy_customer.pk))
        self.assertEqual(response.status_code, 404)

    def test_cannot_update_other_org_customer(self):
        self.client.force_authenticate(self.alice)
        response = self.client.patch(
            self.url(self.fitzone, self.academy_customer.pk), {"name": "Changed"}
        )
        self.assertEqual(response.status_code, 404)
        self.academy_customer.refresh_from_db()
        self.assertEqual(self.academy_customer.name, "Sita")

    def test_cannot_delete_other_org_customer(self):
        self.client.force_authenticate(self.alice)
        response = self.client.delete(self.url(self.fitzone, self.academy_customer.pk))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Customer.objects.filter(pk=self.academy_customer.pk).exists())

    def test_create_assigns_url_org_and_ignores_body_org(self):
        self.client.force_authenticate(self.alice)
        response = self.client.post(
            self.url(self.fitzone),
            {"name": "New", "email": "new@test.com", "organization": self.academy.pk},
        )
        self.assertEqual(response.status_code, 201)
        customer = Customer.objects.get(email="new@test.com")
        self.assertEqual(customer.organization, self.fitzone)

    def test_same_email_allowed_in_different_orgs(self):
        self.client.force_authenticate(self.alice)
        response = self.client.post(
            self.url(self.fitzone), {"name": "Sita2", "email": "sita@test.com"}
        )
        self.assertEqual(response.status_code, 201)

    def test_duplicate_email_in_same_org_rejected(self):
        self.client.force_authenticate(self.alice)
        response = self.client.post(
            self.url(self.fitzone), {"name": "Dup", "email": "ravi@test.com"}
        )
        self.assertEqual(response.status_code, 400)