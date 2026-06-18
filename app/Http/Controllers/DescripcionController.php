<?php

namespace App\Http\Controllers;

use App\Http\Requests\StoreDescripcionRequest;
use App\Http\Requests\UpdateDescripcionRequest;
use App\Http\Resources\DescripcionResource;
use App\Models\Empresa;

class DescripcionController extends Controller
{
    public function show(Empresa $empresa)
    {
        return new DescripcionResource($empresa->descripcion);
    }

    public function store(StoreDescripcionRequest $request, Empresa $empresa)
    {
        $empresa->descripcion()->updateOrCreate(
            ['id_empresas' => $empresa->id],
            $request->validated()
        );

        return redirect()->back()->with('success', 'Descripción guardada.');
    }

    public function update(UpdateDescripcionRequest $request, Empresa $empresa)
    {
        $empresa->descripcion()->updateOrCreate(
            ['id_empresas' => $empresa->id],
            $request->validated()
        );

        return redirect()->back()->with('success', 'Descripción actualizada.');
    }

    public function destroy(Empresa $empresa)
    {
        $empresa->descripcion?->delete();

        return redirect()->back()->with('success', 'Descripción eliminada.');
    }
}
