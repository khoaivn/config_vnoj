import csv
import secrets

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from judge.models import Language, Profile

ALPHABET = 'abcdefghkqtxyz' + 'abcdefghkqtxyz'.upper() + '23456789'


def generate_password():
    return ''.join(secrets.choice(ALPHABET) for _ in range(8))


def add_user(username, fullname, email, password):
    usr = User(username=username, first_name=fullname, email=email, is_active=True)
    usr.set_password(password)
    usr.save()

    profile = Profile(user=usr)
    profile.language = Language.objects.get(key=settings.DEFAULT_USER_LANGUAGE)
    profile.save()


class Command(BaseCommand):
    help = 'batch create users'

    def add_arguments(self, parser):
        parser.add_argument('input', help='csv file containing username and fullname')
        parser.add_argument('output', help='where to store output csv file')

    def handle(self, *args, **options):
        fin = open(options['input'], 'r')
        fout = open(options['output'], 'w', newline='')

        reader = csv.DictReader(fin)
        writer = csv.DictWriter(fout, fieldnames=['username', 'fullname', 'password'])
        writer.writeheader()

        for row in reader:
            username = row['username']
            fullname = row['fullname']
            email = row['email']
            user = User.objects.filter(username=username).first()
            if user is not None:
                if not user.email and email:
                    user.email = email
                    user.save(update_fields=['email'])
                continue

            password = generate_password()

            add_user(username, fullname, email, password)

            writer.writerow({
                'username': username,
                'fullname': fullname,
                'password': password,
            })

        fin.close()
        fout.close()
