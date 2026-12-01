# Copyright 2016 Antiun Ingenieria S.L. - Javier Iniesta
# Copyright 2020 Tecnativa - David Vidal
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import fields

from odoo.addons.base.tests.common import BaseCommon


class TestEventRegistrationMailListWizard(BaseCommon):
    # Keep running as the superuser, as TransactionCase did: the test checks the
    # wizard logic, not access rights.
    _test_user_groups = None

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.mass_mailing_obj = cls.env["mailing.mailing"]
        cls.mail_list = cls.env["mailing.list"].create({"name": "Test 01"})
        cls.contact = cls.env["mailing.contact"].create(
            {
                "name": "Test Contact 01",
                "email": "email01@test.com",
                "list_ids": [[6, 0, [cls.mail_list.id]]],
            }
        )
        cls.event = cls.env["event.event"].create(
            {
                "name": "Test event",
                "date_begin": fields.Datetime.now(),
                "date_end": fields.Datetime.now(),
                "seats_max": "5",
            }
        )
        cls.registration_01 = cls.env["event.registration"].create(
            {
                "name": "Test Registration 01",
                "email": "email01@test.com",
                "event_id": cls.event.id,
            }
        )
        cls.registration_02 = cls.env["event.registration"].create(
            {
                "name": "Test Registration 02",
                "email": "email02@test.com",
                "event_id": cls.event.id,
            }
        )

    def test_add_to_mail_list(self):
        wizard = self.env["event.registration.mail.list.wizard"].create(
            {"mail_list": self.mail_list.id}
        )
        wizard.with_context(
            active_ids=[self.registration_01.id, self.registration_02.id]
        ).add_to_mail_list()
        self.assertEqual(len(self.mail_list.contact_ids), 2)

    def _add_to_list(self, registrations, mail_list=None):
        mail_list = mail_list or self.mail_list
        wizard = self.env["event.registration.mail.list.wizard"].create(
            {"mail_list": mail_list.id}
        )
        wizard.with_context(active_ids=registrations.ids).add_to_mail_list()
        return mail_list

    def test_duplicate_email_in_selection_creates_one_contact(self):
        mail_list = self.env["mailing.list"].create({"name": "Duplicates"})
        duplicate = self.env["event.registration"].create(
            {
                "name": "Test Registration 03",
                "email": self.registration_02.email,
                "event_id": self.event.id,
            }
        )
        self._add_to_list(self.registration_02 | duplicate, mail_list=mail_list)
        self.assertEqual(
            mail_list.contact_ids.mapped("email"), [self.registration_02.email]
        )

    def test_email_comparison_is_case_insensitive(self):
        mail_list = self.env["mailing.list"].create({"name": "Case"})
        mixed = self.env["event.registration"].create(
            {
                "name": "Test Registration 04",
                "email": "Email02@Test.com",
                "event_id": self.event.id,
            }
        )
        self._add_to_list(self.registration_02, mail_list=mail_list)
        self._add_to_list(mixed, mail_list=mail_list)
        self.assertEqual(len(mail_list.contact_ids), 1)

    def test_attendee_without_email_is_not_added(self):
        mail_list = self.env["mailing.list"].create({"name": "No email"})
        no_email = self.env["event.registration"].create(
            {"name": "Test Registration 05", "email": False, "event_id": self.event.id}
        )
        self._add_to_list(no_email, mail_list=mail_list)
        self.assertFalse(mail_list.contact_ids)

    def test_mail_list_is_required(self):
        self.assertTrue(
            self.env["event.registration.mail.list.wizard"]
            ._fields["mail_list"]
            .required
        )
