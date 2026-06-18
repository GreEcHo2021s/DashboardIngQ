<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\HasMany;

class PertenenciaPrincipal extends Model
{
    protected $table = 'pertenencia_principales';

    protected $fillable = ['nombre'];

    public function especificas(): HasMany
    {
        return $this->hasMany(PertenenciaEspecifica::class, 'id_pertenencia_principal');
    }

    public function empresas(): HasMany
    {
        return $this->hasMany(Empresa::class, 'id_pertenencia_principal');
    }
}
