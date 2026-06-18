<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class Ubicacion extends Model
{
    protected $table = 'ubicaciones';

    protected $fillable = [
        'id_empresas',
        'ubicacion',
        'latitud',
        'longitud',
    ];

    protected $casts = [
        'latitud'  => 'decimal:7',
        'longitud' => 'decimal:7',
    ];

    public function empresa(): BelongsTo
    {
        return $this->belongsTo(Empresa::class, 'id_empresas');
    }

    /**
     * Devuelve coordenadas como array [lat, lng] para uso en mapas
     * Uso: $ubicacion->coordenadas → ['lat' => -34.6, 'lng' => -58.4]
     */
    public function getCoordenadasAttribute(): ?array
    {
        if (is_null($this->latitud) || is_null($this->longitud)) {
            return null;
        }
        return [
            'lat' => (float) $this->latitud,
            'lng' => (float) $this->longitud,
        ];
    }
}
