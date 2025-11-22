from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from accounts.models import Business

User = get_user_model()

class Command(BaseCommand):
    help = 'Create a superuser with a default business'

    def add_arguments(self, parser):
        parser.add_argument('--username', type=str, default='admin')
        parser.add_argument('--email', type=str, default='admin@example.com')
        parser.add_argument('--password', type=str, default='admin123')
        parser.add_argument('--business-name', type=str, default='Default Business')

    def handle(self, *args, **options):
        username = options['username']
        email = options['email']
        password = options['password']
        business_name = options['business_name']

        # Create or get the default business
        business, created = Business.objects.get_or_create(
            name=business_name,
            defaults={
                'subscription_plan': 'enterprise',
                'storage_limit': 10737418240,  # 10GB
                'is_active': True
            }
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Created business: {business.name}')
            )
        else:
            self.stdout.write(
                self.style.WARNING(f'Using existing business: {business.name}')
            )

        # Check if user already exists
        if User.objects.filter(username=username).exists():
            self.stdout.write(
                self.style.ERROR(f'User {username} already exists')
            )
            return

        # Create the superuser
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            business=business,
            role='admin',
            is_staff=True,
            is_superuser=True
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created superuser: {username} (email: {email})'
            )
        )
        self.stdout.write(
            self.style.SUCCESS(f'Business: {business.name}')
        ) 