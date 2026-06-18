<?php

namespace App\Http\Controllers;

use App\Http\Requests\StoreEmpresaRequest;
use App\Http\Requests\UpdateEmpresaRequest;
use App\Http\Resources\EmpresaResource;
use App\Models\DatosFinancierosEmpresa;
use App\Models\Descripcion;
use App\Models\Empresa;
use App\Models\Rrhh;
use App\Models\RubroEmpresa;
use App\Models\Ubicacion;
use Illuminate\Http\Request;
use Inertia\Inertia;
use Inertia\Response;

class EmpresaController extends Controller
{
    public function index(Request $request): Response
    {
        $empresas = Empresa::conTodo()
            ->when($request->search, fn($q, $s) => $q->where('nombre', 'like', "%$s%"))
            ->when($request->rubro,  fn($q, $r) => $q->porRubro((int) $r))
            ->when($request->pertenencia, fn($q, $p) => $q->porPertenencia((int) $p))
            ->orderBy('nombre')
            ->paginate(20)
            ->withQueryString();

        return Inertia::render('Empresas/Index', [
            'empresas'                 => EmpresaResource::collection($empresas),
            'filters'                  => $request->only(['search', 'rubro', 'pertenencia']),
            'rubros'                   => \App\Models\Rubro::orderBy('nombre')->get(),
            'pertenencias_principales' => \App\Models\PertenenciaPrincipal::orderBy('nombre')->get(),
        ]);
    }

    public function show(Empresa $empresa): Response
    {
        $empresa->loadMissing([
            'pertenenciaPrincipal',
            'pertenenciasEspecificas',
            'rubros.rubroPrincipal',
            'datosFinancieros',
            'ubicaciones',
            'descripcion',
            'rrhh',
        ]);

        return Inertia::render('Empresas/Show', [
            'empresa' => new EmpresaResource($empresa),
        ]);
    }

    public function create(): Response
    {
        return Inertia::render('Empresas/Create', $this->formData());
    }

    public function store(StoreEmpresaRequest $request)
    {
        $empresa = Empresa::create($request->only('nombre', 'id_pertenencia_principal'));

        $this->syncRelaciones($empresa, $request);

        return redirect()->route('empresas.show', $empresa)
            ->with('success', 'Empresa creada correctamente.');
    }

    public function edit(Empresa $empresa): Response
    {
        $empresa->loadMissing([
            'pertenenciaPrincipal',
            'pertenenciasEspecificas',
            'rubros',
            'datosFinancieros',
            'ubicaciones',
            'descripcion',
            'rrhh',
        ]);

        return Inertia::render('Empresas/Edit', array_merge(
            ['empresa' => new EmpresaResource($empresa)],
            $this->formData()
        ));
    }

    public function update(UpdateEmpresaRequest $request, Empresa $empresa)
    {
        $empresa->update($request->only('nombre', 'id_pertenencia_principal'));

        $this->syncRelaciones($empresa, $request);

        return redirect()->route('empresas.show', $empresa)
            ->with('success', 'Empresa actualizada correctamente.');
    }

    public function destroy(Empresa $empresa)
    {
        $empresa->delete();

        return redirect()->route('empresas.index')
            ->with('success', 'Empresa eliminada correctamente.');
    }

    private function syncRelaciones(Empresa $empresa, Request $request): void
    {
        if ($request->has('pertenencias_especificas')) {
            $empresa->pertenenciasEspecificas()->sync($request->pertenencias_especificas ?? []);
        }

        if ($request->has('rubro')) {
            RubroEmpresa::updateOrCreate(
                ['id_empresas' => $empresa->id],
                [
                    'id_rubro_principal'    => $request->input('rubro.id_rubro_principal'),
                    'id_rubros_adicionales' => $request->input('rubro.id_rubros_adicionales'),
                ]
            );
        }

        if ($request->has('financiero')) {
            DatosFinancierosEmpresa::updateOrCreate(
                ['id_empresas' => $empresa->id],
                $request->input('financiero')
            );
        }

        if ($request->has('ubicaciones')) {
            $empresa->ubicaciones()->delete();
            foreach ($request->input('ubicaciones', []) as $ubicacion) {
                Ubicacion::create(['id_empresas' => $empresa->id] + $ubicacion);
            }
        }

        if ($request->has('descripcion')) {
            Descripcion::updateOrCreate(
                ['id_empresas' => $empresa->id],
                $request->input('descripcion')
            );
        }

        if ($request->has('rrhh')) {
            Rrhh::updateOrCreate(
                ['id_empresas' => $empresa->id],
                $request->input('rrhh')
            );
        }
    }

    private function formData(): array
    {
        return [
            'pertenencias_principales' => \App\Models\PertenenciaPrincipal::with('especificas')->get(),
            'rubros'                   => \App\Models\Rubro::orderBy('nombre')->get(),
        ];
    }
}
