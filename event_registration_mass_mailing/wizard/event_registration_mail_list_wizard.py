# Copyright 2016 Antiun Ingenieria S.L. - Javier Iniesta
# Copyright 2020 Tecnativa - David Vidal
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import Command, fields, models
from odoo.tools import email_normalize


class EventRegistrationMailListWizard(models.TransientModel):
    _name = "event.registration.mail.list.wizard"
    _description = "Create contact mailing list"

    mail_list = fields.Many2one(
        comodel_name="mailing.list", string="Mailing list", required=True
    )
    event_registrations = fields.Many2many(
        comodel_name="event.registration",
        relation="mail_list_wizard_event_registration",
    )

    @staticmethod
    def _email_key(email):
        # Case-insensitive, so John@Example.com and john@example.com are one contact
        return email_normalize(email, strict=False) or email.strip().lower()

    def add_to_mail_list(self):
        seen = {
            self._email_key(email)
            for email in self.mail_list.contact_ids.mapped("email")
            if email
        }
        # Attendees without email cannot receive mail, so they are not added
        registrations = self.env["event.registration"].search(
            [
                ("id", "in", self.env.context.get("active_ids", [])),
                ("email", "!=", False),
            ]
        )
        contacts = []
        for registration in registrations:
            key = self._email_key(registration.email)
            # Adding the key as it is seen also drops duplicates inside the selection
            if key in seen:
                continue
            seen.add(key)
            contacts.append(
                Command.create({"email": registration.email, "name": registration.name})
            )
        self.mail_list.contact_ids = contacts
