from odoo import models
from odoo.fields import Command

# Pas de "nombres magiques" : constantes nommées
COMMISSION_RATE = 0.06
ADMINISTRATIVE_FEES = 100.0


class EstateProperty(models.Model):
    _inherit = ["estate.property"]

    def action_sold(self):
        # Contrôles du module estate d'abord (bien annulé -> UserError)
        res = super().action_sold()
        journal = self.env["account.journal"].search(
            [("type", "=", "sale"), ("company_id", "=", self.env.company.id)],
            limit=1,
        )
        for prop in self:
            self.env["account.move"].create({
                "partner_id": prop.buyer_id.id,
                "move_type": "out_invoice",
                "journal_id": journal.id,
                "invoice_line_ids": [
                    Command.create({
                        "name": prop.name,
                        "quantity": 1.0,
                        "price_unit": prop.selling_price * COMMISSION_RATE,
                    }),
                    Command.create({
                        "name": self.env._("Administrative fees"),
                        "quantity": 1.0,
                        "price_unit": ADMINISTRATIVE_FEES,
                    }),
                ],
            })
        return res
