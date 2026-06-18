<?php

namespace App\Http\Resources;

use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\JsonResource;

class DescripcionResource extends JsonResource
{
    public function toArray(Request $request): array
    {
        return [
            'descripcion' => $this->descripcion,
            'pagina_web'  => $this->pagina_web,
            'imagen_logo' => $this->imagen_logo,
            'logo_url'    => $this->logo_url,
            'historia'    => $this->historia,
        ];
    }
}
