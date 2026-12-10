from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Membership
from .serializers import MembershipSerializer, OrganizationSerializer
from .services import create_organization


class OrganizationListCreateView(APIView):
    def get(self, request):
        memberships = (
            Membership.objects
            .filter(user=request.user)
            .select_related("organization")
        )
        return Response(MembershipSerializer(memberships, many=True).data)

    def post(self, request):
        serializer = OrganizationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        organization = create_organization(
            user=request.user,
            name=serializer.validated_data["name"],
        )
        return Response(
            OrganizationSerializer(organization).data,
            status=status.HTTP_201_CREATED,
        )