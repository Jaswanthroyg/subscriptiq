from django.db import transaction
from django.utils.text import slugify

from .models import Membership, Organization


def generate_unique_slug(name):
    base = slugify(name) or "org"
    slug = base
    counter = 2
    while Organization.objects.filter(slug=slug).exists():
        slug = f"{base}-{counter}"
        counter += 1
    return slug


@transaction.atomic
def create_organization(user, name):
    organization = Organization.objects.create(
        name=name,
        slug=generate_unique_slug(name),
    )
    Membership.objects.create(
        user=user,
        organization=organization,
        role=Membership.Role.OWNER,
    )
    return organization