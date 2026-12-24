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

    profile = Profile(user=usr, is_official_account=True)
    profile.language = Language.objects.get(key=settings.DEFAULT_USER_LANGUAGE)
    profile.save()


class Command(BaseCommand):
    help = 'batch create users'

    def add_arguments(self, parser):
        parser.add_argument('input', help='csv file containing username and fullname')
        parser.add_argument('output', help='where to store output csv file')

    def handle(self, *args, **options):
        fin = open(options['input'], 'r', encoding='utf-8-sig')
        fout = open(options['output'], 'w', newline='', encoding='utf-8-sig')

        reader = csv.DictReader(fin)
        writer = csv.DictWriter(fout, fieldnames=['username', 'fullname', 'password'])
        writer.writeheader()

        for row in reader:
            username = row['username']
            if not username.strip():
                continue
            fullname = row['fullname']
            email = row['email']
            user = User.objects.filter(username=username).first()
            if user is not None:
                update_fields = []
                if user.first_name != fullname:
                    user.first_name = fullname
                    update_fields.append('first_name')
                if not user.email and email:
                    user.email = email
                    update_fields.append('email')
                if update_fields:
                    user.save(update_fields=update_fields)
                profile, _ = Profile.objects.get_or_create(user=user, defaults={'is_official_account': True})
                if not profile.is_official_account:
                    profile.is_official_account = True
                    profile.save(update_fields=['is_official_account'])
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
