<?php

namespace App\Http\Resources;

use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\JsonResource;

class RubroEmpresaResource extends JsonResource
{
    public function toArray(Request $request): array
    {
        return [
            'id_rubro_principal'    => $this->id_rubro_principal,
            'rubro_principal'       => new RubroResource($this->whenLoaded('rubroPrincipal')),
            'id_rubros_adicionales' => $this->id_rubros_adicionales ?? [],
            'rubros_adicionales'    => RubroResource::collection($this->whenLoaded('rubrosAdicionalesModels')),
        ];
    }
}
