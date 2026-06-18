<?php

namespace App\Http\Controllers;

use App\Http\Requests\StoreRubroRequest;
use App\Http\Requests\UpdateRubroRequest;
use App\Http\Resources\RubroResource;
use App\Models\Rubro;
use Inertia\Inertia;

class RubroController extends Controller
{
    public function index()
    {
        return Inertia::render('Rubros/Index', [
            'rubros' => RubroResource::collection(Rubro::orderBy('nombre')->get()),
        ]);
    }

    public function show(Rubro $rubro)
    {
        return new RubroResource($rubro);
    }

    public function store(StoreRubroRequest $request)
    {
        Rubro::create($request->validated());

        return redirect()->back()->with('success', 'Rubro creado.');
    }

    public function update(UpdateRubroRequest $request, Rubro $rubro)
    {
        $rubro->update($request->validated());

        return redirect()->back()->with('success', 'Rubro actualizado.');
    }

    public function destroy(Rubro $rubro)
    {
        $rubro->delete();

        return redirect()->back()->with('success', 'Rubro eliminado.');
    }
}
