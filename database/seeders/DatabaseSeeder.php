<?php

namespace Database\Seeders;

use Illuminate\Database\Seeder;

class DatabaseSeeder extends Seeder
{
    public function run(): void
    {
        $this->call([
            PertenenciaPrincipalSeeder::class,
            PertenenciaEspecificaSeeder::class,
            RubroSeeder::class,
            EmpresaSeeder::class,
        ]);
    }
}
