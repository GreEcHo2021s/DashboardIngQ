<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class DatosFinancierosEmpresa extends Model
{
    protected $table = 'datos_financieros_empresas';

    protected $fillable = [
        'id_empresas',
        'cotizacion_bolsa',
        'resultado_neto_aproximado',
        'url_pagina_financiera',
    ];

    protected $casts = [
        'cotizacion_bolsa'          => 'boolean',
        'resultado_neto_aproximado' => 'decimal:2',
    ];

    public function empresa(): BelongsTo
    {
        return $this->belongsTo(Empresa::class, 'id_empresas');
    }

    /**
     * Resultado formateado con símbolo (USD)
     * Uso: $empresa->datosFinancieros->resultado_formateado
     */
    public function getResultadoFormateadoAttribute(): string
    {
        if (is_null($this->resultado_neto_aproximado)) {
            return 'N/D';
        }
        return 'USD ' . number_format($this->resultado_neto_aproximado, 2, ',', '.');
    }
}
