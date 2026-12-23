# Copyright 2021 Tecnativa - Jairo Llopis
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SaleReport(models.Model):
    _inherit = "sale.report"

    event_reservation_type_id = fields.Many2one(
        comodel_name="event.type",
        readonly=True,
        string="Event reservation type",
    )

    def _select_dict(self, table):
        return super()._select_dict(table) | {
            "event_reservation_type_id": table.event_reservation_type_id,
        }

    def _groupby_list(self, table):
        return super()._groupby_list(table) + [table.event_reservation_type_id]
