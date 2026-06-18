<?php

namespace App\Http\Resources;

use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\JsonResource;

class PertenenciaEspecificaResource extends JsonResource
{
    public function toArray(Request $request): array
    {
        return [
            'id'                       => $this->id,
            'nombre'                   => $this->nombre,
            'id_pertenencia_principal' => $this->id_pertenencia_principal,
            'principal'                => new PertenenciaPrincipalResource($this->whenLoaded('principal')),
        ];
    }
}
