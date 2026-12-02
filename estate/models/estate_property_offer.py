from odoo import api, fields, models
from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Offer related to a property"

    price = fields.Float()
    status = fields.Selection([("accepted", "Accepted"), ("refused", "Refused")], copy=False)
    partner_id = fields.Many2one("res.partner", required=True)
    property_id = fields.Many2one("estate.property", required=True)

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
