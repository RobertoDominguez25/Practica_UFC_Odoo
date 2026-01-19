# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class peleador(models.Model):
    _name = 'ufc.peleador'
    _description = 'ufc.peleador'
    _rec_name = 'nombre'

    nombre = fields.Char(string ="Nombre y Apellidos", readonly = False, 
                         required = True, help = "Introduzca el nombre y 1 apellido" )
    apodo = fields.Char(string="Apodo")
    edad = fields.Integer(string="Edad")
    nacionalidad = fields.Char(string="Nacionalidad")
    foto = fields.Binary(string="Foto")
    victorias = fields.Integer(string="Victorias", default=0)
    derrotas = fields.Integer(string="Derrotas", default=0)
    empates = fields.Integer(string="Empates", default=0)
    peso_actual = fields.Float(string="Peso Actual (kg)")


    # Relación Many2one (Muchos peleadores pertenecen a una división) 
    # Usamos compute para que se asigne sola según el peso, cumpliendo con @api.depends
    division = fields.Many2one('ufc.division', string="División",compute="_compute_division", ondelete = "cascade")

    #Relación Many2many (Un peleador puede tener varias especialidades/bases)
    especialidad = fields.Many2many('ufc.especialidad', string="Especialidades")

    p4p = fields.One2many(string = "Ranking Libra por Libra", comodel_name = "ufc.p4p", inverse_name = "peleador_id")

     # Dentro de class peleador(models.Model):
    historial_ids = fields.One2many('ufc.historial', 'peleador_id', string="Historial de Peleas")
    
    # Campo computado para mostrar el récord resumido 
    record = fields.Char(string="Récord Total", compute="_compute_display_record", store=True)

    @api.depends('victorias', 'derrotas', 'empates')
    def _compute_display_record(self):
        for record in self:
            record.record = f"{record.victorias}-{record.derrotas}-{record.empates}"

    # Lógica avanzada usando ORM: search() 
    @api.depends('peso_actual')
    def _compute_division(self):
        for rec in self:
            if rec.peso_actual:
                # Buscamos la división cuyo límite de peso sea el más cercano por arriba 
                division_adecuada = self.env['ufc.division'].search([
                    ('peso', '>=', rec.peso_actual)
                ], order='peso asc', limit=1)
                rec.division = division_adecuada.id if division_adecuada else False
            else:
                rec.division = False
   


class division(models.Model):
    _name = 'ufc.division'
    _description = 'ufc.division'
    _rec_name = 'nombre'

    nombre = fields.Char(string ="Nombre de la division", readonly = False, 
                         required = True, help = "Introduzca el nombre de la division" )
    peso = fields.Float(string="Límite de Peso (kg)", required=True)

    peleador = fields.One2many(string = "Peleador", 
                               comodel_name = "ufc.peleador", inverse_name = "division")

    
class especialidad(models.Model):
    _name = 'ufc.especialidad'
    _description = 'ufc.especialidad'

    nombre = fields.Char(string="Arte Marcial", required=True)
    descripcion = fields.Text(string="Descripción")

    peleador = fields.Many2many('ufc.peleador', string="Peleador")


class p4p(models.Model):
    _name = 'ufc.p4p'
    _description = 'ufc.p4p'
    _order = 'puntuacion desc' # Ordena automáticamente de mayor a menor puntuación

    # Relación Many2one 
    peleador_id = fields.Many2one('ufc.peleador', string="Peleador", required=True, ondelete = "cascade")
    
    # Campos relacionales computados: traen los datos de 'ufc.peleador' 
    victorias = fields.Integer(related='peleador_id.victorias', string="Victorias", store=True)
    derrotas = fields.Integer(related='peleador_id.derrotas', string="Derrotas", store=True)
    
    # Factor subjetivo para el ranking
    voto_prensa = fields.Integer(string="Puntos de Prensa (0-100)", default=50)

    
    # Campo computado avanzado almacenado en BBDD 
    puntuacion = fields.Float(string="Score P4P", compute="_compute_p4p_score", store=True)

    @api.depends('victorias', 'derrotas', 'voto_prensa') # Uso de decoradores 
    def _compute_p4p_score(self):
        for record in self:
            record.puntuacion = (record.victorias * 3) - (record.derrotas * 2) + record.voto_prensa




class historial(models.Model):
    _name = 'ufc.historial'
    _description = 'Historial de Combates'

    # Relación Many2one con tu modelo ufc.peleador
    peleador_id = fields.Many2one('ufc.peleador', string="Peleador Principal", required=True)
    oponente_id = fields.Many2one('ufc.peleador', string="Oponente", required=True)
    
    fecha = fields.Date(string="Fecha del Encuentro", default=fields.Date.today)
    
    resultado = fields.Selection([
        ('victoria', 'Victoria'),
        ('derrota', 'Derrota'),
        ('empate', 'Empate')
    ], string="Resultado", required=True)

    metodo = fields.Selection([
        ('ko', 'KO/TKO'),
        ('sumision', 'Sumisión'),
        ('decision', 'Decisión')
    ], string="Método de Finalización")

    # Restricción para evitar errores lógicos (Manejo de errores)
    @api.constrains('peleador_id', 'oponente_id')
    def _check_distintos_peleadores(self):
        for record in self:
            if record.peleador_id == record.oponente_id:
                raise ValidationError("Un peleador no puede pelear contra sí mismo.")

