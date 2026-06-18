<?php

namespace App\Http\Resources;

use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\JsonResource;

class RrhhResource extends JsonResource
{
    public function toArray(Request $request): array
    {
        return [
            'pagina_linkedin'    => $this->pagina_linkedin,
            'personas_rrhh'      => $this->personas_rrhh,
            'dotacion_formateada'=> $this->dotacion_formateada,
        ];
    }
}
