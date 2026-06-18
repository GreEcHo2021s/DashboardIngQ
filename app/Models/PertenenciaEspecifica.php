<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\BelongsToMany;

class PertenenciaEspecifica extends Model
{
    protected $table = 'pertenencia_especificas';

    protected $fillable = [
        'id_pertenencia_principal',
        'nombre',
    ];

    public function principal(): BelongsTo
    {
        return $this->belongsTo(PertenenciaPrincipal::class, 'id_pertenencia_principal');
    }

    public function empresas(): BelongsToMany
    {
        return $this->belongsToMany(
            Empresa::class,
            'empresa_pertenencia_especifica',
            'id_pertenencia_especifica',
            'id_empresas'
        );
    }
}
