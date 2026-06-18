<?php

namespace App\Http\Resources;

use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\JsonResource;

class DatosFinancierosResource extends JsonResource
{
    public function toArray(Request $request): array
    {
        return [
            'cotizacion_bolsa'           => $this->cotizacion_bolsa,
            'resultado_neto_aproximado'  => $this->resultado_neto_aproximado,
            'resultado_formateado'       => $this->resultado_formateado,
            'url_pagina_financiera'      => $this->url_pagina_financiera,
        ];
    }
}
