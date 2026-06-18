<?php

namespace Database\Seeders;

use App\Models\DatosFinancierosEmpresa;
use App\Models\Descripcion;
use App\Models\Empresa;
use App\Models\PertenenciaEspecifica;
use App\Models\PertenenciaPrincipal;
use App\Models\Rrhh;
use App\Models\Rubro;
use App\Models\RubroEmpresa;
use App\Models\Ubicacion;
use Illuminate\Database\Seeder;

class EmpresaSeeder extends Seeder
{
    public function run(): void
    {
        foreach ($this->datos() as $dato) {
            $pp = PertenenciaPrincipal::where('nombre', $dato['pertenencia_principal'])->first();
            $pe = PertenenciaEspecifica::where('nombre', $dato['pertenencia_especifica'])->first();

            $empresa = Empresa::firstOrCreate(
                ['nombre' => $dato['nombre']],
                ['id_pertenencia_principal' => $pp?->id]
            );

            if ($pe) {
                $empresa->pertenenciasEspecificas()->syncWithoutDetaching([$pe->id]);
            }

            $rubroPrincipal = Rubro::where('nombre', $dato['rubro_principal'])->first();
            $rubrosAdicionales = Rubro::whereIn('nombre', $dato['rubros_adicionales'])->pluck('id')->toArray();

            RubroEmpresa::updateOrCreate(
                ['id_empresas' => $empresa->id],
                [
                    'id_rubro_principal'    => $rubroPrincipal?->id,
                    'id_rubros_adicionales' => $rubrosAdicionales ?: null,
                ]
            );

            DatosFinancierosEmpresa::updateOrCreate(
                ['id_empresas' => $empresa->id],
                $dato['financiero']
            );

            foreach ($dato['ubicaciones'] as $ubicacion) {
                Ubicacion::firstOrCreate(
                    ['id_empresas' => $empresa->id, 'ubicacion' => $ubicacion['ubicacion']],
                    ['latitud' => $ubicacion['latitud'], 'longitud' => $ubicacion['longitud']]
                );
            }

            Descripcion::updateOrCreate(
                ['id_empresas' => $empresa->id],
                $dato['descripcion']
            );

            Rrhh::updateOrCreate(
                ['id_empresas' => $empresa->id],
                $dato['rrhh']
            );
        }
    }

    private function datos(): array
    {
        return [
            [
                'nombre'                 => 'YPF S.A.',
                'pertenencia_principal'  => 'Estatal',
                'pertenencia_especifica' => 'Nacional',
                'rubro_principal'        => 'Petroquímica',
                'rubros_adicionales'     => ['Plásticos y polímeros'],
                'financiero'             => [
                    'cotizacion_bolsa'          => true,
                    'resultado_neto_aproximado' => 1200.00,
                    'url_pagina_financiera'     => 'https://www.ypf.com/inversores',
                ],
                'ubicaciones' => [
                    ['ubicacion' => 'Buenos Aires, Argentina',             'latitud' => -34.6037, 'longitud' => -58.3816],
                    ['ubicacion' => 'Plaza Huincul, Neuquén, Argentina',   'latitud' => -38.9323, 'longitud' => -69.2153],
                ],
                'descripcion' => [
                    'descripcion' => 'Principal empresa energética de Argentina, líder en exploración, producción y refinación de petróleo y gas.',
                    'pagina_web'  => 'https://www.ypf.com',
                    'historia'    => '<p>Fundada en 1922, YPF fue la primera empresa petrolera estatal del mundo. Tras su privatización en los 90 y renacionalización en 2012, es hoy el principal actor del sector energético argentino.</p>',
                ],
                'rrhh' => ['pagina_linkedin' => 'https://www.linkedin.com/company/ypf', 'personas_rrhh' => 22000],
            ],
            [
                'nombre'                 => 'Dow Argentina S.A.',
                'pertenencia_principal'  => 'Multinacional',
                'pertenencia_especifica' => 'Subsidiaria',
                'rubro_principal'        => 'Petroquímica',
                'rubros_adicionales'     => ['Plásticos y polímeros', 'Química fina y especialidades'],
                'financiero'             => [
                    'cotizacion_bolsa'          => false,
                    'resultado_neto_aproximado' => 380.00,
                    'url_pagina_financiera'     => null,
                ],
                'ubicaciones' => [
                    ['ubicacion' => 'Buenos Aires, Argentina',                   'latitud' => -34.6037, 'longitud' => -58.3816],
                    ['ubicacion' => 'Bahía Blanca, Buenos Aires, Argentina',     'latitud' => -38.7183, 'longitud' => -62.2661],
                ],
                'descripcion' => [
                    'descripcion' => 'Subsidiaria del grupo Dow, opera el complejo petroquímico de Bahía Blanca, uno de los más grandes de Sudamérica.',
                    'pagina_web'  => 'https://www.dow.com/ar',
                    'historia'    => '<p>Dow inició operaciones en Argentina en la década de 1950. Su planta de Bahía Blanca produce polietileno de baja y alta densidad para el mercado local y de exportación.</p>',
                ],
                'rrhh' => ['pagina_linkedin' => 'https://www.linkedin.com/company/dow', 'personas_rrhh' => 1800],
            ],
            [
                'nombre'                 => 'BASF Argentina S.A.',
                'pertenencia_principal'  => 'Multinacional',
                'pertenencia_especifica' => 'Subsidiaria',
                'rubro_principal'        => 'Química fina y especialidades',
                'rubros_adicionales'     => ['Agroquímica y fertilizantes', 'Pinturas y recubrimientos'],
                'financiero'             => [
                    'cotizacion_bolsa'          => false,
                    'resultado_neto_aproximado' => 290.00,
                    'url_pagina_financiera'     => null,
                ],
                'ubicaciones' => [
                    ['ubicacion' => 'Buenos Aires, Argentina', 'latitud' => -34.6037, 'longitud' => -58.3816],
                ],
                'descripcion' => [
                    'descripcion' => 'Subsidiaria del grupo alemán BASF SE. Opera en agroquímicos, nutrición animal y química de especialidades.',
                    'pagina_web'  => 'https://www.basf.com/ar',
                    'historia'    => '<p>BASF está presente en Argentina desde 1926, consolidando su liderazgo en soluciones químicas para la agricultura, la industria y el consumo masivo.</p>',
                ],
                'rrhh' => ['pagina_linkedin' => 'https://www.linkedin.com/company/basf', 'personas_rrhh' => 950],
            ],
            [
                'nombre'                 => 'Atanor S.C.A.',
                'pertenencia_principal'  => 'Privada nacional',
                'pertenencia_especifica' => 'Gran empresa',
                'rubro_principal'        => 'Agroquímica y fertilizantes',
                'rubros_adicionales'     => ['Química fina y especialidades'],
                'financiero'             => [
                    'cotizacion_bolsa'          => false,
                    'resultado_neto_aproximado' => 120.00,
                    'url_pagina_financiera'     => null,
                ],
                'ubicaciones' => [
                    ['ubicacion' => 'Río Tercero, Córdoba, Argentina', 'latitud' => -32.1728, 'longitud' => -64.1117],
                    ['ubicacion' => 'Buenos Aires, Argentina',          'latitud' => -34.6037, 'longitud' => -58.3816],
                ],
                'descripcion' => [
                    'descripcion' => 'Principal productor nacional de herbicidas, insecticidas y materias primas para agroquímicos.',
                    'pagina_web'  => 'https://www.atanor.com.ar',
                    'historia'    => '<p>Atanor fue fundada en 1938 en Río Tercero, Córdoba. Es pionera en la producción de agroquímicos en Argentina y una de las mayores plantas químicas integradas del país.</p>',
                ],
                'rrhh' => ['pagina_linkedin' => 'https://www.linkedin.com/company/atanor', 'personas_rrhh' => 700],
            ],
            [
                'nombre'                 => 'Profertil S.A.',
                'pertenencia_principal'  => 'Privada nacional',
                'pertenencia_especifica' => 'Joint Venture',
                'rubro_principal'        => 'Agroquímica y fertilizantes',
                'rubros_adicionales'     => [],
                'financiero'             => [
                    'cotizacion_bolsa'          => false,
                    'resultado_neto_aproximado' => 450.00,
                    'url_pagina_financiera'     => null,
                ],
                'ubicaciones' => [
                    ['ubicacion' => 'Bahía Blanca, Buenos Aires, Argentina', 'latitud' => -38.7183, 'longitud' => -62.2661],
                ],
                'descripcion' => [
                    'descripcion' => 'Mayor exportadora de fertilizantes nitrogenados de Argentina. Produce urea granulada y soluciones nitrogenadas.',
                    'pagina_web'  => 'https://www.profertil.com.ar',
                    'historia'    => '<p>Profertil fue creada en 1997 como joint venture entre YPF y Agrium (hoy Nutrien). Su planta de Bahía Blanca tiene capacidad de 1,1 millones de toneladas anuales de urea.</p>',
                ],
                'rrhh' => ['pagina_linkedin' => 'https://www.linkedin.com/company/profertil', 'personas_rrhh' => 450],
            ],
            [
                'nombre'                 => 'Solvay Indupa S.A.I.C.',
                'pertenencia_principal'  => 'Multinacional',
                'pertenencia_especifica' => 'Subsidiaria',
                'rubro_principal'        => 'Plásticos y polímeros',
                'rubros_adicionales'     => ['Química fina y especialidades'],
                'financiero'             => [
                    'cotizacion_bolsa'          => true,
                    'resultado_neto_aproximado' => 85.00,
                    'url_pagina_financiera'     => 'https://www.bolsar.com',
                ],
                'ubicaciones' => [
                    ['ubicacion' => 'Bahía Blanca, Buenos Aires, Argentina', 'latitud' => -38.7183, 'longitud' => -62.2661],
                ],
                'descripcion' => [
                    'descripcion' => 'Productora de PVC y derivados del cloro, perteneciente al grupo belga Solvay. Mayor productor de PVC de Sudamérica.',
                    'pagina_web'  => 'https://www.solvayindupa.com',
                    'historia'    => '<p>Indupa fue fundada en Argentina en 1949. Tras su fusión con Solvay, opera el mayor complejo de PVC de la región en Bahía Blanca.</p>',
                ],
                'rrhh' => ['pagina_linkedin' => 'https://www.linkedin.com/company/solvay', 'personas_rrhh' => 600],
            ],
            [
                'nombre'                 => 'Petroquímica Cuyo S.A.I.C.',
                'pertenencia_principal'  => 'Privada nacional',
                'pertenencia_especifica' => 'Gran empresa',
                'rubro_principal'        => 'Plásticos y polímeros',
                'rubros_adicionales'     => ['Petroquímica'],
                'financiero'             => [
                    'cotizacion_bolsa'          => false,
                    'resultado_neto_aproximado' => 55.00,
                    'url_pagina_financiera'     => null,
                ],
                'ubicaciones' => [
                    ['ubicacion' => 'Luján de Cuyo, Mendoza, Argentina', 'latitud' => -33.0528, 'longitud' => -68.8772],
                ],
                'descripcion' => [
                    'descripcion' => 'Productora de polipropileno a partir de propileno derivado del procesamiento de gas natural cuyana.',
                    'pagina_web'  => 'https://www.petroquimicacuyo.com.ar',
                    'historia'    => '<p>Opera desde 1989 en Mendoza aprovechando el gas natural regional para producir polipropileno destinado a la industria plástica nacional.</p>',
                ],
                'rrhh' => ['pagina_linkedin' => null, 'personas_rrhh' => 180],
            ],
            [
                'nombre'                 => 'Air Liquide Argentina S.A.',
                'pertenencia_principal'  => 'Multinacional',
                'pertenencia_especifica' => 'Subsidiaria',
                'rubro_principal'        => 'Gases industriales',
                'rubros_adicionales'     => [],
                'financiero'             => [
                    'cotizacion_bolsa'          => false,
                    'resultado_neto_aproximado' => 160.00,
                    'url_pagina_financiera'     => null,
                ],
                'ubicaciones' => [
                    ['ubicacion' => 'Munro, Buenos Aires, Argentina', 'latitud' => -34.5218, 'longitud' => -58.5163],
                ],
                'descripcion' => [
                    'descripcion' => 'Proveedor líder de gases industriales, medicinales y especiales para la industria argentina desde 1907.',
                    'pagina_web'  => 'https://www.airliquide.com/argentina',
                    'historia'    => '<p>Air Liquide opera en Argentina desde 1907, proveyendo oxígeno, nitrógeno, argón y gases especiales a siderurgia, petroquímica, alimentación y salud.</p>',
                ],
                'rrhh' => ['pagina_linkedin' => 'https://www.linkedin.com/company/air-liquide', 'personas_rrhh' => 820],
            ],
            [
                'nombre'                 => 'Akzo Nobel Argentina S.A.',
                'pertenencia_principal'  => 'Multinacional',
                'pertenencia_especifica' => 'Subsidiaria',
                'rubro_principal'        => 'Pinturas y recubrimientos',
                'rubros_adicionales'     => [],
                'financiero'             => [
                    'cotizacion_bolsa'          => false,
                    'resultado_neto_aproximado' => 75.00,
                    'url_pagina_financiera'     => null,
                ],
                'ubicaciones' => [
                    ['ubicacion' => 'Buenos Aires, Argentina', 'latitud' => -34.6037, 'longitud' => -58.3816],
                ],
                'descripcion' => [
                    'descripcion' => 'Produce pinturas decorativas e industriales bajo marcas Alba y Loxon. Subsidiaria del grupo holandés AkzoNobel.',
                    'pagina_web'  => 'https://www.akzonobel.com/ar',
                    'historia'    => '<p>AkzoNobel opera en Argentina con las marcas Alba y Loxon, íconos del mercado de pinturas decorativas, con plantas de producción en el Gran Buenos Aires.</p>',
                ],
                'rrhh' => ['pagina_linkedin' => 'https://www.linkedin.com/company/akzonobel', 'personas_rrhh' => 550],
            ],
            [
                'nombre'                 => 'Lanxess Argentina S.A.',
                'pertenencia_principal'  => 'Multinacional',
                'pertenencia_especifica' => 'Subsidiaria',
                'rubro_principal'        => 'Química fina y especialidades',
                'rubros_adicionales'     => ['Agroquímica y fertilizantes'],
                'financiero'             => [
                    'cotizacion_bolsa'          => false,
                    'resultado_neto_aproximado' => 45.00,
                    'url_pagina_financiera'     => null,
                ],
                'ubicaciones' => [
                    ['ubicacion' => 'Buenos Aires, Argentina', 'latitud' => -34.6037, 'longitud' => -58.3816],
                ],
                'descripcion' => [
                    'descripcion' => 'Filial del grupo alemán Lanxess, especializada en química de especialidades para protección de cultivos y tratamiento de agua.',
                    'pagina_web'  => 'https://www.lanxess.com.ar',
                    'historia'    => '<p>Lanxess opera en Argentina proveyendo insumos para la industria agroquímica, cuero y tratamiento de agua, como continuidad de las operaciones de Bayer MaterialScience.</p>',
                ],
                'rrhh' => ['pagina_linkedin' => 'https://www.linkedin.com/company/lanxess', 'personas_rrhh' => 120],
            ],
        ];
    }
}
