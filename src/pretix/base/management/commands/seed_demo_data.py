#
# This file is part of pretix (Community Edition).
#
# Copyright (C) 2014-2020  Raphael Michel and contributors
# Copyright (C) 2020-today pretix GmbH and contributors
#
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU Affero General
# Public License as published by the Free Software Foundation in version 3 of the License.
#
# ADDITIONAL TERMS APPLY: Pursuant to Section 7 of the GNU Affero General Public License, additional terms are
# applicable granting you additional permissions and placing additional restrictions on your usage of this software.
# Please refer to the pretix LICENSE file to obtain the full terms applicable to this work. If you did not receive
# this file, see <https://pretix.eu/about/en/license>.
#
# This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied
# warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU Affero General Public License for more
# details.
#
# You should have received a copy of the GNU Affero General Public License along with this program.  If not, see
# <https://www.gnu.org/licenses/>.
#
"""
Management command to seed demo data for showcasing the pretix ticketing platform.
This creates realistic sample data including organizers, events, items, orders, and more.
"""

from datetime import timedelta
from decimal import Decimal
import random

from django.core.management.base import BaseCommand
from django.utils import timezone
from django_scopes import scopes_disabled

from pretix.base.models import (
    Checkin, CheckinList, Event, Item, ItemCategory, ItemVariation,
    Order, OrderFee, OrderPayment, OrderPosition, Organizer, Question,
    QuestionOption, Quota, SalesChannel, Team, TaxRule, User, Voucher,
)


class Command(BaseCommand):
    help = 'Seed demo data for showcasing pretix features'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing demo data before seeding',
        )

    @scopes_disabled()
    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING('Seeding demo data for pretix...'))

        if options['clear']:
            self.clear_demo_data()

        # Create demo admin user
        admin_user = self.create_admin_user()

        # Create organizers
        tech_organizer = self.create_tech_organizer()
        music_organizer = self.create_music_organizer()

        # Create teams
        self.create_teams(tech_organizer, admin_user)
        self.create_teams(music_organizer, admin_user)

        # Create events with full data
        self.create_tech_conference(tech_organizer)
        self.create_music_festival(music_organizer)
        self.create_workshop_series(tech_organizer)

        self.stdout.write(self.style.SUCCESS('\nDemo data seeded successfully!'))
        self.stdout.write(self.style.SUCCESS('Admin login: admin@pretix.demo / Demo@Admin123'))
        self.stdout.write(self.style.SUCCESS('\nOrganizers created:'))
        self.stdout.write(f'  - Tech Events Co (slug: techevents)')
        self.stdout.write(f'  - Soundwave Productions (slug: soundwave)')
        self.stdout.write(self.style.SUCCESS('\nEvents created:'))
        self.stdout.write(f'  - TechConf 2025 (tech conference with workshops)')
        self.stdout.write(f'  - Summer Beats Festival 2025 (music festival)')
        self.stdout.write(f'  - Python Mastery Workshop Series')

    def clear_demo_data(self):
        """Clear existing demo data"""
        self.stdout.write('Clearing existing demo data...')

        # Delete events and all related data
        for organizer in Organizer.objects.filter(slug__in=['techevents', 'soundwave']):
            for event in organizer.events.all():
                # Delete in proper order to handle foreign key constraints
                Checkin.objects.filter(list__event=event).delete()
                CheckinList.objects.filter(event=event).delete()
                OrderPosition.objects.filter(order__event=event).delete()
                OrderPayment.objects.filter(order__event=event).delete()
                Order.objects.filter(event=event).delete()
                Voucher.objects.filter(event=event).delete()
                Quota.objects.filter(event=event).delete()
                Question.objects.filter(event=event).delete()
                Item.objects.filter(event=event).delete()
                ItemCategory.objects.filter(event=event).delete()
                TaxRule.objects.filter(event=event).delete()
                event.subevents.all().delete()
                event.delete()
            # Delete sales channels
            organizer.sales_channels.all().delete()
            # Delete teams
            organizer.teams.all().delete()
            # Now delete the organizer
            organizer.delete()

        # Delete demo admin user
        User.objects.filter(email='admin@pretix.demo').delete()

        self.stdout.write(self.style.SUCCESS('Demo data cleared.'))

    def create_admin_user(self):
        """Create demo admin user"""
        self.stdout.write('Creating admin user...')

        try:
            user = User.objects.get(email='admin@pretix.demo')
            self.stdout.write('  Admin user already exists')
        except User.DoesNotExist:
            user = User.objects.create_user(
                email='admin@pretix.demo',
                password='Demo@Admin123',
            )
            user.is_staff = True
            user.fullname = 'Demo Administrator'
            user.save()
            self.stdout.write(self.style.SUCCESS('  Created admin user: admin@pretix.demo'))

        return user

    def create_tech_organizer(self):
        """Create tech events organizer"""
        self.stdout.write('Creating Tech Events organizer...')

        organizer, created = Organizer.objects.get_or_create(
            slug='techevents',
            defaults={
                'name': 'Tech Events Co',
            }
        )

        if created:
            # Enable plugins
            organizer.plugins = ','.join([
                'pretix.plugins.banktransfer',
                'pretix.plugins.stripe',
                'pretix.plugins.paypal',
                'pretix.plugins.ticketoutputpdf',
                'pretix.plugins.checkinlists',
                'pretix.plugins.statistics',
                'pretix.plugins.sendmail',
            ])
            organizer.save()

            # Create default sales channel
            SalesChannel.objects.get_or_create(
                organizer=organizer,
                identifier='web',
                defaults={
                    'label': 'Online Shop',
                    'type': 'pretix.base.channels.WebshopSalesChannel',
                }
            )
            self.stdout.write(self.style.SUCCESS('  Created: Tech Events Co'))
        else:
            # Ensure sales channel exists
            SalesChannel.objects.get_or_create(
                organizer=organizer,
                identifier='web',
                defaults={
                    'label': 'Online Shop',
                    'type': 'pretix.base.channels.WebshopSalesChannel',
                }
            )

        return organizer

    def create_music_organizer(self):
        """Create music events organizer"""
        self.stdout.write('Creating Music Events organizer...')

        organizer, created = Organizer.objects.get_or_create(
            slug='soundwave',
            defaults={
                'name': 'Soundwave Productions',
            }
        )

        if created:
            organizer.plugins = ','.join([
                'pretix.plugins.banktransfer',
                'pretix.plugins.stripe',
                'pretix.plugins.ticketoutputpdf',
                'pretix.plugins.checkinlists',
                'pretix.plugins.statistics',
            ])
            organizer.save()

            # Create default sales channel
            SalesChannel.objects.get_or_create(
                organizer=organizer,
                identifier='web',
                defaults={
                    'label': 'Online Shop',
                    'type': 'pretix.base.channels.WebshopSalesChannel',
                }
            )
            self.stdout.write(self.style.SUCCESS('  Created: Soundwave Productions'))
        else:
            # Ensure sales channel exists
            SalesChannel.objects.get_or_create(
                organizer=organizer,
                identifier='web',
                defaults={
                    'label': 'Online Shop',
                    'type': 'pretix.base.channels.WebshopSalesChannel',
                }
            )

        return organizer

    def create_teams(self, organizer, admin_user):
        """Create teams for an organizer"""
        team, created = Team.objects.get_or_create(
            organizer=organizer,
            name='Administrators',
            defaults={
                'all_events': True,
                'can_create_events': True,
                'can_change_teams': True,
                'can_manage_gift_cards': True,
                'can_change_items': True,
                'can_change_event_settings': True,
                'can_change_vouchers': True,
                'can_view_vouchers': True,
                'can_change_orders': True,
                'can_view_orders': True,
                'can_manage_customers': True,
                'can_change_organizer_settings': True,
            }
        )

        if created:
            team.members.add(admin_user)
            self.stdout.write(f'  Created team: {team.name} for {organizer.name}')

    def create_tech_conference(self, organizer):
        """Create a tech conference event with full data"""
        self.stdout.write('Creating TechConf 2025...')

        # Event dates
        event_date = timezone.now() + timedelta(days=90)
        presale_start = timezone.now() - timedelta(days=30)
        presale_end = event_date - timedelta(days=1)

        event, created = Event.objects.get_or_create(
            organizer=organizer,
            slug='techconf2025',
            defaults={
                'name': 'TechConf 2025',
                'date_from': event_date,
                'date_to': event_date + timedelta(days=2),
                'presale_start': presale_start,
                'presale_end': presale_end,
                'location': 'San Francisco Convention Center, 747 Howard St, San Francisco, CA 94103',
                'is_public': True,
                'live': True,
            }
        )

        if not created:
            self.stdout.write('  TechConf 2025 already exists')
            return

        # Configure event settings
        event.settings.timezone = 'America/Los_Angeles'
        event.settings.locales = ['en', 'de', 'es']
        event.settings.locale = 'en'
        event.settings.show_quota_left = True
        event.settings.waiting_list_enabled = True
        event.settings.attendee_names_required = True
        event.settings.attendee_emails_required = True

        # Create tax rule
        tax_rule = TaxRule.objects.create(
            event=event,
            name='Sales Tax',
            rate=Decimal('8.625'),
            price_includes_tax=False,
        )

        # Create item categories
        cat_tickets = ItemCategory.objects.create(
            event=event,
            name='Conference Tickets',
            position=0,
        )
        cat_workshops = ItemCategory.objects.create(
            event=event,
            name='Workshop Add-ons',
            position=1,
        )
        cat_extras = ItemCategory.objects.create(
            event=event,
            name='Extras',
            position=2,
        )

        # Create ticket items
        early_bird = Item.objects.create(
            event=event,
            category=cat_tickets,
            name='Early Bird Ticket',
            default_price=Decimal('299.00'),
            tax_rule=tax_rule,
            description='Full conference access for 3 days. Limited availability!',
            position=0,
            active=True,
            available_from=presale_start,
            available_until=presale_start + timedelta(days=14),
        )

        regular = Item.objects.create(
            event=event,
            category=cat_tickets,
            name='Regular Ticket',
            default_price=Decimal('499.00'),
            tax_rule=tax_rule,
            description='Full conference access for 3 days including all keynotes and sessions.',
            position=1,
            active=True,
        )

        vip = Item.objects.create(
            event=event,
            category=cat_tickets,
            name='VIP Pass',
            default_price=Decimal('999.00'),
            tax_rule=tax_rule,
            description='Premium access with reserved seating, VIP lounge, speaker meet & greet, and exclusive networking events.',
            position=2,
            active=True,
        )

        student = Item.objects.create(
            event=event,
            category=cat_tickets,
            name='Student Ticket',
            default_price=Decimal('149.00'),
            tax_rule=tax_rule,
            description='Discounted ticket for students. Valid student ID required at check-in.',
            position=3,
            active=True,
        )

        # Create workshop items
        workshop_ai = Item.objects.create(
            event=event,
            category=cat_workshops,
            name='AI/ML Workshop',
            default_price=Decimal('199.00'),
            tax_rule=tax_rule,
            description='Hands-on workshop: Building Production ML Pipelines (4 hours)',
            position=0,
            active=True,
        )

        workshop_cloud = Item.objects.create(
            event=event,
            category=cat_workshops,
            name='Cloud Architecture Workshop',
            default_price=Decimal('179.00'),
            tax_rule=tax_rule,
            description='Deep dive into scalable cloud architecture patterns (3 hours)',
            position=1,
            active=True,
        )

        workshop_security = Item.objects.create(
            event=event,
            category=cat_workshops,
            name='Security Best Practices',
            default_price=Decimal('149.00'),
            tax_rule=tax_rule,
            description='Application security fundamentals and OWASP Top 10 (2 hours)',
            position=2,
            active=True,
        )

        # Create extras
        tshirt = Item.objects.create(
            event=event,
            category=cat_extras,
            name='Conference T-Shirt',
            default_price=Decimal('35.00'),
            tax_rule=tax_rule,
            description='Official TechConf 2025 T-Shirt',
            position=0,
            active=True,
        )

        # Add t-shirt variations
        for size in ['S', 'M', 'L', 'XL', 'XXL']:
            ItemVariation.objects.create(
                item=tshirt,
                value=size,
                default_price=None,  # Use item's default price
                active=True,
            )

        lunch = Item.objects.create(
            event=event,
            category=cat_extras,
            name='Lunch Package (3 days)',
            default_price=Decimal('75.00'),
            tax_rule=tax_rule,
            description='Catered lunch for all 3 conference days',
            position=1,
            active=True,
        )

        # Create quotas
        Quota.objects.create(
            event=event,
            name='Early Bird Quota',
            size=100,
        ).items.add(early_bird)

        Quota.objects.create(
            event=event,
            name='Regular Tickets',
            size=500,
        ).items.add(regular)

        Quota.objects.create(
            event=event,
            name='VIP Passes',
            size=50,
        ).items.add(vip)

        Quota.objects.create(
            event=event,
            name='Student Tickets',
            size=100,
        ).items.add(student)

        workshop_quota = Quota.objects.create(
            event=event,
            name='Workshop Seats',
            size=30,
        )
        workshop_quota.items.add(workshop_ai, workshop_cloud, workshop_security)

        extras_quota = Quota.objects.create(
            event=event,
            name='Extras',
            size=1000,
        )
        extras_quota.items.add(tshirt, lunch)

        # Create questions
        Question.objects.create(
            event=event,
            question='What is your job title?',
            type=Question.TYPE_STRING,
            required=False,
            position=0,
        ).items.add(regular, vip, early_bird)

        dietary = Question.objects.create(
            event=event,
            question='Do you have any dietary requirements?',
            type=Question.TYPE_CHOICE_MULTIPLE,
            required=False,
            position=1,
        )
        dietary.items.add(lunch)
        for option in ['Vegetarian', 'Vegan', 'Gluten-free', 'Halal', 'Kosher', 'No restrictions']:
            QuestionOption.objects.create(question=dietary, answer=option)

        # Create vouchers
        Voucher.objects.create(
            event=event,
            code='SPEAKER25',
            valid_until=presale_end,
            price_mode='percent',
            value=Decimal('25.00'),
            max_usages=50,
            comment='Speaker discount code',
        )

        Voucher.objects.create(
            event=event,
            code='PARTNER50',
            valid_until=presale_end,
            price_mode='percent',
            value=Decimal('50.00'),
            max_usages=20,
            comment='Partner company discount',
        )

        # Create check-in list
        checkin_list = CheckinList.objects.create(
            event=event,
            name='Main Entrance',
            all_products=True,
        )

        # Create sample orders
        self.create_sample_orders(event, [early_bird, regular, vip, student], tax_rule)

        self.stdout.write(self.style.SUCCESS('  Created: TechConf 2025 with full data'))

    def create_music_festival(self, organizer):
        """Create a music festival event"""
        self.stdout.write('Creating Summer Beats Festival 2025...')

        event_date = timezone.now() + timedelta(days=120)
        presale_start = timezone.now() - timedelta(days=60)

        event, created = Event.objects.get_or_create(
            organizer=organizer,
            slug='summerbeats2025',
            defaults={
                'name': 'Summer Beats Festival 2025',
                'date_from': event_date,
                'date_to': event_date + timedelta(days=3),
                'presale_start': presale_start,
                'presale_end': event_date - timedelta(days=1),
                'location': 'Golden Gate Park, San Francisco, CA',
                'is_public': True,
                'live': True,
            }
        )

        if not created:
            self.stdout.write('  Summer Beats Festival already exists')
            return

        event.settings.timezone = 'America/Los_Angeles'
        event.settings.show_quota_left = True
        event.settings.attendee_names_required = True

        # Create categories
        cat_passes = ItemCategory.objects.create(
            event=event,
            name='Festival Passes',
            position=0,
        )
        cat_camping = ItemCategory.objects.create(
            event=event,
            name='Camping & Accommodation',
            position=1,
        )

        # Create passes
        day_pass = Item.objects.create(
            event=event,
            category=cat_passes,
            name='Single Day Pass',
            default_price=Decimal('89.00'),
            description='Access for one day of the festival',
            active=True,
        )

        # Add day variations
        for day in ['Friday', 'Saturday', 'Sunday']:
            ItemVariation.objects.create(
                item=day_pass,
                value=day,
                active=True,
            )

        weekend_pass = Item.objects.create(
            event=event,
            category=cat_passes,
            name='3-Day Weekend Pass',
            default_price=Decimal('199.00'),
            description='Full festival access for all 3 days',
            active=True,
        )

        vip_pass = Item.objects.create(
            event=event,
            category=cat_passes,
            name='VIP Experience',
            default_price=Decimal('499.00'),
            description='Premium viewing areas, backstage tours, artist meet & greets, complimentary drinks',
            active=True,
        )

        # Camping options
        tent_camping = Item.objects.create(
            event=event,
            category=cat_camping,
            name='Tent Camping Spot',
            default_price=Decimal('75.00'),
            description='Bring your own tent - includes access to shower facilities',
            active=True,
        )

        glamping = Item.objects.create(
            event=event,
            category=cat_camping,
            name='Glamping Package',
            default_price=Decimal('350.00'),
            description='Pre-set luxury tent with bed, lighting, and power outlet',
            active=True,
        )

        # Create quotas
        Quota.objects.create(event=event, name='Day Passes', size=5000).items.add(day_pass)
        Quota.objects.create(event=event, name='Weekend Passes', size=3000).items.add(weekend_pass)
        Quota.objects.create(event=event, name='VIP Passes', size=200).items.add(vip_pass)
        Quota.objects.create(event=event, name='Camping', size=500).items.add(tent_camping)
        Quota.objects.create(event=event, name='Glamping', size=50).items.add(glamping)

        # Check-in list
        CheckinList.objects.create(
            event=event,
            name='Festival Entrance',
            all_products=True,
        )

        # Sample orders
        self.create_sample_orders(event, [weekend_pass, vip_pass], None)

        self.stdout.write(self.style.SUCCESS('  Created: Summer Beats Festival 2025'))

    def create_workshop_series(self, organizer):
        """Create a workshop series with subevents"""
        self.stdout.write('Creating Python Workshop Series...')

        base_date = timezone.now() + timedelta(days=30)

        event, created = Event.objects.get_or_create(
            organizer=organizer,
            slug='python-mastery',
            defaults={
                'name': 'Python Mastery Workshop Series',
                'date_from': base_date,
                'presale_start': timezone.now(),
                'location': 'Online & In-Person',
                'is_public': True,
                'live': True,
                'has_subevents': True,
            }
        )

        if not created:
            self.stdout.write('  Workshop series already exists')
            return

        event.settings.timezone = 'America/Los_Angeles'
        event.settings.attendee_emails_required = True

        # Create workshop item
        workshop = Item.objects.create(
            event=event,
            name='Workshop Session',
            default_price=Decimal('79.00'),
            description='2-hour hands-on workshop session',
            active=True,
        )

        Quota.objects.create(
            event=event,
            name='Workshop Seats',
            size=25,
        ).items.add(workshop)

        # Create subevents (workshop sessions)
        workshops = [
            ('Python Fundamentals', 7),
            ('Data Analysis with Pandas', 14),
            ('Web Development with Django', 21),
            ('API Development with FastAPI', 28),
            ('Testing & Best Practices', 35),
        ]

        for name, days_offset in workshops:
            event.subevents.create(
                name=name,
                date_from=base_date + timedelta(days=days_offset),
                active=True,
                is_public=True,
            )

        self.stdout.write(self.style.SUCCESS('  Created: Python Workshop Series with 5 sessions'))

    def create_sample_orders(self, event, items, tax_rule):
        """Create sample orders for an event"""
        self.stdout.write('  Creating sample orders...')

        # Get sales channel for this organizer
        sales_channel = SalesChannel.objects.get(
            organizer=event.organizer,
            identifier='web'
        )

        first_names = ['John', 'Sarah', 'Michael', 'Emily', 'David', 'Lisa', 'James', 'Emma', 'Robert', 'Jennifer']
        last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Wilson', 'Moore']

        statuses = [
            (Order.STATUS_PAID, 15),
            (Order.STATUS_PENDING, 5),
            (Order.STATUS_EXPIRED, 2),
            (Order.STATUS_CANCELED, 1),
        ]

        order_count = 0
        for status, count in statuses:
            for i in range(count):
                first_name = random.choice(first_names)
                last_name = random.choice(last_names)
                email = f'{first_name.lower()}.{last_name.lower()}{random.randint(1, 99)}@example.com'
                item = random.choice(items)

                order = Order.objects.create(
                    event=event,
                    email=email,
                    status=status,
                    datetime=timezone.now() - timedelta(days=random.randint(1, 30)),
                    expires=timezone.now() + timedelta(days=7),
                    locale='en',
                    total=item.default_price,
                    sales_channel=sales_channel,
                )

                position = OrderPosition.objects.create(
                    order=order,
                    item=item,
                    price=item.default_price,
                    attendee_name_parts={'_scheme': 'given_family', 'given_name': first_name, 'family_name': last_name},
                    attendee_email=email,
                    tax_rate=tax_rule.rate if tax_rule else Decimal('0.00'),
                    tax_value=item.default_price * (tax_rule.rate / 100) if tax_rule else Decimal('0.00'),
                )

                if status == Order.STATUS_PAID:
                    OrderPayment.objects.create(
                        order=order,
                        amount=order.total,
                        provider='manual',
                        state=OrderPayment.PAYMENT_STATE_CONFIRMED,
                    )

                    # Create some check-ins for paid orders
                    if random.random() > 0.5:
                        checkin_list = event.checkin_lists.first()
                        if checkin_list:
                            Checkin.objects.create(
                                position=position,
                                list=checkin_list,
                                datetime=event.date_from - timedelta(hours=random.randint(1, 5)),
                            )

                order_count += 1

        self.stdout.write(f'    Created {order_count} sample orders')
