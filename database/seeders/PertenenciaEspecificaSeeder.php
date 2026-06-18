<?php

namespace Database\Seeders;

use App\Models\PertenenciaEspecifica;
use App\Models\PertenenciaPrincipal;
use Illuminate\Database\Seeder;

class PertenenciaEspecificaSeeder extends Seeder
{
    public function run(): void
    {
        $data = [
            'Privada nacional' => ['Pyme', 'Gran empresa', 'Familiar'],
            'Multinacional'    => ['Subsidiaria', 'Joint Venture', 'Representación comercial'],
            'Estatal'          => ['Nacional', 'Provincial', 'Municipal'],
            'Cooperativa'      => ['Producción', 'Consumo'],
        ];

        foreach ($data as $principal => $especificas) {
            $pp = PertenenciaPrincipal::where('nombre', $principal)->first();
            foreach ($especificas as $nombre) {
                PertenenciaEspecifica::firstOrCreate([
                    'id_pertenencia_principal' => $pp->id,
                    'nombre'                   => $nombre,
                ]);
            }
        }
    }
}
