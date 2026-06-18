<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class StoreEmpresaRequest extends FormRequest
{
    public function authorize(): bool { return true; }

    public function rules(): array
    {
        return [
            'nombre'                          => ['required', 'string', 'max:255'],
            'id_pertenencia_principal'        => ['nullable', 'integer', 'exists:pertenencia_principales,id'],
            'pertenencias_especificas'        => ['nullable', 'array'],
            'pertenencias_especificas.*'      => ['integer', 'exists:pertenencia_especificas,id'],

            // Rubro
            'rubro.id_rubro_principal'        => ['nullable', 'integer', 'exists:rubros,id'],
            'rubro.id_rubros_adicionales'     => ['nullable', 'array'],
            'rubro.id_rubros_adicionales.*'   => ['integer', 'exists:rubros,id'],

            // Datos financieros
            'financiero.cotizacion_bolsa'         => ['nullable', 'boolean'],
            'financiero.resultado_neto_aproximado'=> ['nullable', 'numeric', 'min:0'],
            'financiero.url_pagina_financiera'    => ['nullable', 'url', 'max:500'],

            // Ubicaciones
            'ubicaciones'                    => ['nullable', 'array'],
            'ubicaciones.*.ubicacion'        => ['required_with:ubicaciones.*', 'string', 'max:255'],
            'ubicaciones.*.latitud'          => ['nullable', 'numeric', 'between:-90,90'],
            'ubicaciones.*.longitud'         => ['nullable', 'numeric', 'between:-180,180'],

            // Descripción
            'descripcion.descripcion'        => ['nullable', 'string', 'max:2000'],
            'descripcion.pagina_web'         => ['nullable', 'url', 'max:500'],
            'descripcion.imagen_logo'        => ['nullable', 'string', 'max:500'],
            'descripcion.historia'           => ['nullable', 'string'],

            // RRHH
            'rrhh.pagina_linkedin'           => ['nullable', 'url', 'max:500'],
            'rrhh.personas_rrhh'             => ['nullable', 'integer', 'min:0'],
        ];
    }
}
