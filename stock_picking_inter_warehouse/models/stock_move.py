from odoo import fields, models


class StockMove(models.Model):
    _inherit = "stock.move"

    inter_warehouse_picking_id = fields.Many2one(
        "stock.picking",
        "Inter-Warehouse Picking",
    )

    def _action_done(self, cancel_backorder=False):
        moves = super()._action_done(cancel_backorder)
        moves_to_push = moves.filtered(
            lambda m: m.picking_id.type_inter_warehouse_transfer
        )
        if moves_to_push:
            new_push_moves = moves_to_push._push_apply()
            new_push_moves._action_confirm()
        return moves

    def _search_picking_for_assignation(self):
        # We do not want to merge pickings made in a transfer
        # between warehouses
        res = super()._search_picking_for_assignation()
        if res and any(
            self.move_orig_ids.mapped("picking_type_id").mapped(
                "disable_merge_picking_moves"
            )
        ):
            domain = self._search_picking_for_assignation_domain()
            picking = (
                self.env["stock.picking"]
                .search(domain)
                .filtered(
                    lambda x: x.move_lines.inter_warehouse_picking_id
                    == self.inter_warehouse_picking_id
                )
            )
            return picking or False
        return res

    def _assign_picking_post_process(self, new=False):
        res = super()._assign_picking_post_process(new=new)
        if self.inter_warehouse_picking_id and new:
            self._action_assign()
        return res
