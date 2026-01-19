# -*- coding: utf-8 -*-
# from odoo import http


# class Ufc(http.Controller):
#     @http.route('/ufc/ufc', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/ufc/ufc/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('ufc.listing', {
#             'root': '/ufc/ufc',
#             'objects': http.request.env['ufc.ufc'].search([]),
#         })

#     @http.route('/ufc/ufc/objects/<model("ufc.ufc"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('ufc.object', {
#             'object': obj
#         })

