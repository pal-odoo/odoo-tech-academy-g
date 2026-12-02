from odoo import fields, models


class EstatePropertyTag(models.Model):
    _name = "estate.property.tag"
    _description = "Real Estate Property Tag"
    _order = "name"

    name = fields.Char(required=True)
    color = fields.Integer()
    property_ids = fields.Many2many("estate.property", string="Properties")

    _unique_name = models.Constraint(
        "UNIQUE(name)",
        "A tag with this name already exists.",
    )
