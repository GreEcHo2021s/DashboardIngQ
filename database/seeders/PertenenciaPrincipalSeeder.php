<?php

namespace Database\Seeders;

use App\Models\PertenenciaPrincipal;
use Illuminate\Database\Seeder;

class PertenenciaPrincipalSeeder extends Seeder
{
    public function run(): void
    {
        foreach (['Privada nacional', 'Multinacional', 'Estatal', 'Cooperativa'] as $nombre) {
            PertenenciaPrincipal::firstOrCreate(['nombre' => $nombre]);
        }
    }
}
