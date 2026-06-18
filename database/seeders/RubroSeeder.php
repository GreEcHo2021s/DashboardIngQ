<?php

namespace Database\Seeders;

use App\Models\Rubro;
use Illuminate\Database\Seeder;

class RubroSeeder extends Seeder
{
    public function run(): void
    {
        $rubros = [
            'Petroquímica',
            'Agroquímica y fertilizantes',
            'Pinturas y recubrimientos',
            'Química fina y especialidades',
            'Plásticos y polímeros',
            'Gases industriales',
            'Farmoquímica',
            'Minería y minerales industriales',
            'Adhesivos y selladores',
            'Detergentes y productos de limpieza',
        ];

        foreach ($rubros as $nombre) {
            Rubro::firstOrCreate(['nombre' => $nombre]);
        }
    }
}
