from odoo import SUPERUSER_ID, api


def create_inter_warehouse_routes(env):
    env["res.company"].create_missing_route()


def post_init_hook(env):
    create_inter_warehouse_routes(env)
