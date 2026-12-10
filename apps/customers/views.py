from apps.common.viewsets import OrgScopedViewSet

from .models import Customer
from .serializers import CustomerSerializer


class CustomerViewSet(OrgScopedViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer