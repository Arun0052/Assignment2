import csv
from django.core.management.base import BaseCommand
from app1.models import Product

class Command(BaseCommand):
    help = 'Import products from a CSV file'

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help='Path to the CSV file')

    def handle(self, *args, **kwargs):
        csv_file = kwargs['csv_file']

        with open(csv_file, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                Product.objects.create(
                    name=row['name'],
                    category=row['category'],
                    price=row['price'],
                    stock=row['stock'],
                    created_at=row['created_at'] if 'created_at' in row else None
                )

        self.stdout.write(self.style.SUCCESS('✅ Products imported successfully!'))
