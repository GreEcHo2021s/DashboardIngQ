<?php

namespace App\Http\Resources;

use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\JsonResource;

class UbicacionResource extends JsonResource
{
    public function toArray(Request $request): array
    {
        return [
            'id'          => $this->id,
            'ubicacion'   => $this->ubicacion,
            'latitud'     => $this->latitud ? (float) $this->latitud : null,
            'longitud'    => $this->longitud ? (float) $this->longitud : null,
            'coordenadas' => $this->coordenadas,
        ];
    }
}
