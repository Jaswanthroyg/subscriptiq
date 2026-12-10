from django.shortcuts import get_object_or_404
from rest_framework import viewsets

from apps.organizations.models import Membership


class OrgScopedViewSet(viewsets.ModelViewSet):
    """
    Base class for every organization-owned resource.
    Resolves the organization from the URL, verifies the user is a member,
    and scopes all queries to that organization.
    """

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)  # authentication runs first
        membership = get_object_or_404(
            Membership.objects.select_related("organization"),
            user=request.user,
            organization__slug=kwargs["org_slug"],
        )
        request.membership = membership
        request.organization = membership.organization

    def get_queryset(self):
        return super().get_queryset().filter(organization=self.request.organization)

    def perform_create(self, serializer):
        serializer.save(organization=self.request.organization)