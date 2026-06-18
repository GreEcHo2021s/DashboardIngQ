<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class RubroEmpresa extends Model
{
    protected $table = 'rubros_empresas';

    protected $fillable = [
        'id_empresas',
        'id_rubro_principal',
        'id_rubros_adicionales',
    ];

    protected $casts = [
        'id_rubros_adicionales' => 'array',
    ];

    public function empresa(): BelongsTo
    {
        return $this->belongsTo(Empresa::class, 'id_empresas');
    }

    public function rubroPrincipal(): BelongsTo
    {
        return $this->belongsTo(Rubro::class, 'id_rubro_principal');
    }

    /**
     * Devuelve los objetos Rubro de los rubros adicionales
     * Uso: $empresa->rubros->rubrosAdicionalesModels()
     */
    public function rubrosAdicionalesModels()
    {
        if (empty($this->id_rubros_adicionales)) {
            return collect();
        }
        return Rubro::whereIn('id', $this->id_rubros_adicionales)->get();
    }
}
