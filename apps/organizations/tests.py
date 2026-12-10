from django.urls import reverse
from rest_framework.test import APITestCase

from apps.accounts.models import User
from .models import Membership, Organization

URL = "/api/organizations/"


class OrganizationTests(APITestCase):
    def setUp(self):
        self.alice = User.objects.create_user(
            email="alice@test.com", full_name="Alice", password="StrongPass#123"
        )
        self.bob = User.objects.create_user(
            email="bob@test.com", full_name="Bob", password="StrongPass#123"
        )

    def test_unauthenticated_cannot_access(self):
        response = self.client.get(URL)
        self.assertEqual(response.status_code, 401)

    def test_create_org_makes_creator_owner(self):
        self.client.force_authenticate(self.alice)
        response = self.client.post(URL, {"name": "FitZone Gym"})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["slug"], "fitzone-gym")

        membership = Membership.objects.get(user=self.alice)
        self.assertEqual(membership.role, Membership.Role.OWNER)

    def test_same_name_gets_unique_slug(self):
        self.client.force_authenticate(self.alice)
        self.client.post(URL, {"name": "FitZone"})
        response = self.client.post(URL, {"name": "FitZone"})
        self.assertEqual(response.data["slug"], "fitzone-2")

    def test_user_only_sees_own_organizations(self):
        self.client.force_authenticate(self.alice)
        self.client.post(URL, {"name": "FitZone"})

        self.client.force_authenticate(self.bob)
        self.client.post(URL, {"name": "CodeAcademy"})

        response = self.client.get(URL)
        names = [m["organization"]["name"] for m in response.data]
        self.assertEqual(names, ["CodeAcademy"])

    def test_user_can_belong_to_multiple_orgs(self):
        self.client.force_authenticate(self.alice)
        self.client.post(URL, {"name": "One"})
        self.client.post(URL, {"name": "Two"})
        self.assertEqual(Membership.objects.filter(user=self.alice).count(), 2)

    def test_slug_cannot_be_set_by_client(self):
        self.client.force_authenticate(self.alice)
        response = self.client.post(URL, {"name": "Real", "slug": "hacked"})
        self.assertEqual(response.data["slug"], "real")