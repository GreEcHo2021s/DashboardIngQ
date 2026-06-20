<?php

namespace Database\Seeders;

use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\DB;

/**
 * Importa los 10 CSV generados por dashboard-ingq-pipeline/run_all.py exportar.
 *
 * Uso:
 *   php artisan db:seed --class=PipelineSeeder
 *
 * Es idempotente: re-correrlo actualiza registros existentes sin duplicar.
 * No interfiere con DatabaseSeeder ni con los scripts Python.
 */
class PipelineSeeder extends Seeder
{
    private string $salida;

    public function run(): void
    {
        $this->salida = base_path('dashboard-ingq-pipeline/salida');

        if (! is_dir($this->salida)) {
            $this->command->error(
                "Carpeta salida/ no encontrada.\n" .
                "Correr primero desde dashboard-ingq-pipeline/:\n" .
                "  python run_all.py exportar"
            );
            return;
        }

        // Orden respeta FKs: pertenencias → empresas → tablas dependientes
        $this->importar('01_pertenencia_principales.csv',       'pertenencia_principales');
        $this->importar('02_pertenencia_especificas.csv',       'pertenencia_especificas');
        $this->importar('03_empresas.csv',                      'empresas');
        $this->importar('04_empresa_pertenencia_especifica.csv','empresa_pertenencia_especifica');
        $this->importar('05_rubros.csv',                        'rubros');
        $this->importar('06_rubros_empresas.csv',               'rubros_empresas');
        $this->importar('07_datos_financieros_empresas.csv',    'datos_financieros_empresas');
        $this->importar('08_ubicaciones.csv',                   'ubicaciones');
        $this->importar('09_descripciones.csv',                 'descripciones');

        // 10_rrhh.csv viene en latin-1 y tiene columnas extra que no existen en la migración
        $this->importar('10_rrhh.csv', 'rrhh', 'ISO-8859-1', ['formulario', 'pagina_careers']);
    }

    private function importar(
        string $archivo,
        string $tabla,
        string $encoding = 'UTF-8',
        array $omitir = []
    ): void {
        $ruta = $this->salida . DIRECTORY_SEPARATOR . $archivo;

        if (! file_exists($ruta)) {
            $this->command->warn("  · {$archivo} — no encontrado, salteo");
            return;
        }

        $handle = fopen($ruta, 'r');

        $cabecera = fgetcsv($handle);
        if ($encoding !== 'UTF-8') {
            $cabecera = array_map(
                fn ($h) => mb_convert_encoding(trim($h), 'UTF-8', $encoding),
                $cabecera
            );
        }

        // Índice posición → nombre de columna, excluyendo las omitidas
        $omitirSet = array_flip(array_map('strtolower', $omitir));
        $mapa = [];
        foreach ($cabecera as $pos => $col) {
            $col = trim($col);
            if (! isset($omitirSet[strtolower($col)])) {
                $mapa[$pos] = $col;
            }
        }

        $columnasSinId = array_values(
            array_filter(array_values($mapa), fn ($c) => $c !== 'id')
        );

        $filas = [];
        while (($row = fgetcsv($handle)) !== false) {
            if ($encoding !== 'UTF-8') {
                $row = array_map(
                    fn ($v) => $v !== null ? mb_convert_encoding($v, 'UTF-8', $encoding) : null,
                    $row
                );
            }

            $fila = [];
            foreach ($mapa as $pos => $col) {
                $fila[$col] = $this->castear($col, $row[$pos] ?? null);
            }
            $filas[] = $fila;
        }

        fclose($handle);

        if (empty($filas)) {
            $this->command->line("  · {$archivo} — vacío");
            return;
        }

        foreach (array_chunk($filas, 500) as $chunk) {
            DB::table($tabla)->upsert($chunk, ['id'], $columnasSinId);
        }

        $this->command->info(sprintf(
            '  · %-44s → %-32s %4d filas',
            $archivo, $tabla, count($filas)
        ));
    }

    private function castear(string $col, mixed $val): mixed
    {
        // Cadena vacía → null en todos los campos
        if ($val === '' || $val === null) {
            return null;
        }

        if (in_array($col, ['created_at', 'updated_at', 'deleted_at'])) {
            return $this->normalizarFecha($val);
        }

        // CSV exporta 0/1 como string; MySQL espera tinyint
        if ($col === 'cotizacion_bolsa') {
            return (int) $val;
        }

        return $val;
    }

    private function normalizarFecha(string $val): ?string
    {
        // Ya en formato ISO: "2025-01-01 00:00:00"
        if (preg_match('/^\d{4}-\d{2}-\d{2}/', $val)) {
            return $val;
        }

        // Formato del seed original: "1/1/2025 0:00" o "31/12/2025 23:59"
        if (preg_match('#^(\d{1,2})/(\d{1,2})/(\d{4})\s+(\d{1,2}):(\d{2})(?::(\d{2}))?$#', $val, $m)) {
            return sprintf(
                '%04d-%02d-%02d %02d:%02d:%02d',
                (int) $m[3], (int) $m[2], (int) $m[1],
                (int) $m[4], (int) $m[5], (int) ($m[6] ?? 0)
            );
        }

        return null;
    }
}
