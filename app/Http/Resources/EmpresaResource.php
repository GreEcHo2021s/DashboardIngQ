<?php

namespace App\Http\Resources;

use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\JsonResource;

class EmpresaResource extends JsonResource
{
    public function toArray(Request $request): array
    {
        return [
            'id'     => $this->id,
            'nombre' => $this->nombre,

            'pertenencia_principal'   => new PertenenciaPrincipalResource($this->whenLoaded('pertenenciaPrincipal')),
            'pertenencias_especificas'=> PertenenciaEspecificaResource::collection($this->whenLoaded('pertenenciasEspecificas')),

            'rubro'             => new RubroEmpresaResource($this->whenLoaded('rubros')),
            'datos_financieros' => new DatosFinancierosResource($this->whenLoaded('datosFinancieros')),
            'ubicaciones'       => UbicacionResource::collection($this->whenLoaded('ubicaciones')),
            'descripcion'       => new DescripcionResource($this->whenLoaded('descripcion')),
            'rrhh'              => new RrhhResource($this->whenLoaded('rrhh')),

            'created_at' => $this->created_at?->toDateTimeString(),
            'updated_at' => $this->updated_at?->toDateTimeString(),
        ];
    }
}
