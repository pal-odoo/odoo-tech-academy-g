from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Offer related to a property"
    _order = "price desc"

    price = fields.Float()
    status = fields.Selection([("accepted", "Accepted"), ("refused", "Refused")], copy=False)
    partner_id = fields.Many2one("res.partner", required=True)
    property_id = fields.Many2one("estate.property", required=True)
    property_type_id = fields.Many2one(
        related="property_id.property_type_id", string="Property Type", store=True,
    )
    validity = fields.Integer(string="Validity (days)", default=7)
    date_deadline = fields.Date(
        string="Deadline",
        compute="_compute_date_deadline",
        inverse="_inverse_date_deadline",
    )

    def _base_date(self):
        # create_date est un Datetime, vide tant que l'offre n'est pas enregistrée
        self.ensure_one()
        return self.create_date.date() if self.create_date else fields.Date.today()

    @api.depends("create_date", "validity")
    def _compute_date_deadline(self):
        for offer in self:
            offer.date_deadline = offer._base_date() + timedelta(days=offer.validity)

    def _inverse_date_deadline(self):
        for offer in self.filtered("date_deadline"):
            offer.validity = (offer.date_deadline - offer._base_date()).days

    def action_accept(self):
        for offer in self:
            offer.status = "accepted"
            offer.property_id.write({
                "state": "offer_accepted",
                "selling_price": offer.price,
                "buyer_id": offer.partner_id.id,
            })
        return True

    def action_refuse(self):
        self.status = "refused"
        return True

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            # property_id arrive sous forme d'entier dans vals
            prop = self.env["estate.property"].browse(vals.get("property_id"))
            best_price = max(prop.offer_ids.mapped("price"), default=0.0)
            if vals.get("price", 0.0) < best_price:
                raise UserError(self.env._(
                    "The offer must be higher than %(price)s.", price=best_price,
                ))
            prop.state = "offer_received"
        return super().create(vals_list)
