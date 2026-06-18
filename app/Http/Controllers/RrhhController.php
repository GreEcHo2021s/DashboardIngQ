<?php

namespace App\Http\Controllers;

use App\Http\Requests\StoreRrhhRequest;
use App\Http\Requests\UpdateRrhhRequest;
use App\Http\Resources\RrhhResource;
use App\Models\Empresa;

class RrhhController extends Controller
{
    public function show(Empresa $empresa)
    {
        return new RrhhResource($empresa->rrhh);
    }

    public function store(StoreRrhhRequest $request, Empresa $empresa)
    {
        $empresa->rrhh()->updateOrCreate(
            ['id_empresas' => $empresa->id],
            $request->validated()
        );

        return redirect()->back()->with('success', 'Datos de RRHH guardados.');
    }

    public function update(UpdateRrhhRequest $request, Empresa $empresa)
    {
        $empresa->rrhh()->updateOrCreate(
            ['id_empresas' => $empresa->id],
            $request->validated()
        );

        return redirect()->back()->with('success', 'Datos de RRHH actualizados.');
    }

    public function destroy(Empresa $empresa)
    {
        $empresa->rrhh?->delete();

        return redirect()->back()->with('success', 'Datos de RRHH eliminados.');
    }
}
