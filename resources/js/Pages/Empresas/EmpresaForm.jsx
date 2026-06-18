import { useState } from 'react'
import { Link } from '@inertiajs/react'

function SectionCard({ title, children }) {
    return (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-6">
            <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-5">{title}</h3>
            {children}
        </div>
    )
}

function FormRow({ label, error, children, required }) {
    return (
        <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
                {label} {required && <span className="text-red-500">*</span>}
            </label>
            {children}
            {error && <p className="mt-1 text-xs text-red-600">{error}</p>}
        </div>
    )
}

const inputCls = "w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
const textareaCls = inputCls + " resize-none"

export default function EmpresaForm({ data, setData, errors, pertenencias_principales, rubros, submitLabel, onCancel }) {
    const [activeTab, setActiveTab] = useState('basica')

    const tabs = [
        { id: 'basica',     label: 'Información básica' },
        { id: 'rubros',     label: 'Rubros' },
        { id: 'descripcion',label: 'Descripción' },
        { id: 'financiero', label: 'Financiero' },
        { id: 'rrhh',       label: 'RRHH' },
        { id: 'ubicaciones',label: 'Ubicaciones' },
    ]

    // Pertenencias específicas filtradas según la principal seleccionada
    const especificasFiltradas = pertenencias_principales
        ?.find(p => p.id == data.id_pertenencia_principal)
        ?.especificas ?? []

    function togglePertenenciaEspecifica(id) {
        const ids = data.pertenencias_especificas ?? []
        setData('pertenencias_especificas',
            ids.includes(id) ? ids.filter(x => x !== id) : [...ids, id]
        )
    }

    function toggleRubroAdicional(id) {
        const ids = data.rubro?.id_rubros_adicionales ?? []
        setData('rubro', {
            ...data.rubro,
            id_rubros_adicionales: ids.includes(id) ? ids.filter(x => x !== id) : [...ids, id]
        })
    }

    function addUbicacion() {
        setData('ubicaciones', [
            ...(data.ubicaciones ?? []),
            { ubicacion: '', latitud: '', longitud: '' }
        ])
    }

    function removeUbicacion(i) {
        setData('ubicaciones', data.ubicaciones.filter((_, idx) => idx !== i))
    }

    function updateUbicacion(i, field, value) {
        const updated = [...data.ubicaciones]
        updated[i] = { ...updated[i], [field]: value }
        setData('ubicaciones', updated)
    }

    return (
        <div>
            {/* Tabs */}
            <div className="flex gap-1 bg-gray-100 rounded-xl p-1 mb-6 overflow-x-auto">
                {tabs.map(tab => (
                    <button
                        key={tab.id}
                        type="button"
                        onClick={() => setActiveTab(tab.id)}
                        className={[
                            'flex-1 min-w-max px-3 py-2 rounded-lg text-sm font-medium transition-colors whitespace-nowrap',
                            activeTab === tab.id
                                ? 'bg-white text-gray-900 shadow-sm'
                                : 'text-gray-500 hover:text-gray-700',
                        ].join(' ')}
                    >
                        {tab.label}
                    </button>
                ))}
            </div>

            {/* Tab: Información básica */}
            {activeTab === 'basica' && (
                <SectionCard title="Información básica">
                    <div className="flex flex-col gap-5">
                        <FormRow label="Nombre de la empresa" error={errors.nombre} required>
                            <input
                                type="text"
                                value={data.nombre}
                                onChange={e => setData('nombre', e.target.value)}
                                className={inputCls}
                                placeholder="Ej: YPF S.A."
                            />
                        </FormRow>

                        <FormRow label="Pertenencia principal" error={errors.id_pertenencia_principal}>
                            <select
                                value={data.id_pertenencia_principal ?? ''}
                                onChange={e => {
                                    setData('id_pertenencia_principal', e.target.value)
                                    setData('pertenencias_especificas', [])
                                }}
                                className={inputCls + ' bg-white'}
                            >
                                <option value="">Seleccionar...</option>
                                {pertenencias_principales?.map(p => (
                                    <option key={p.id} value={p.id}>{p.nombre}</option>
                                ))}
                            </select>
                        </FormRow>

                        {especificasFiltradas.length > 0 && (
                            <FormRow label="Pertenencias específicas" error={errors.pertenencias_especificas}>
                                <div className="flex flex-wrap gap-2 mt-1">
                                    {especificasFiltradas.map(pe => (
                                        <label key={pe.id} className="flex items-center gap-2 cursor-pointer">
                                            <input
                                                type="checkbox"
                                                checked={(data.pertenencias_especificas ?? []).includes(pe.id)}
                                                onChange={() => togglePertenenciaEspecifica(pe.id)}
                                                className="rounded border-gray-300 text-blue-600"
                                            />
                                            <span className="text-sm text-gray-700">{pe.nombre}</span>
                                        </label>
                                    ))}
                                </div>
                            </FormRow>
                        )}
                    </div>
                </SectionCard>
            )}

            {/* Tab: Rubros */}
            {activeTab === 'rubros' && (
                <SectionCard title="Rubros">
                    <div className="flex flex-col gap-5">
                        <FormRow label="Rubro principal" error={errors['rubro.id_rubro_principal']}>
                            <select
                                value={data.rubro?.id_rubro_principal ?? ''}
                                onChange={e => setData('rubro', { ...data.rubro, id_rubro_principal: e.target.value })}
                                className={inputCls + ' bg-white'}
                            >
                                <option value="">Seleccionar...</option>
                                {rubros?.map(r => (
                                    <option key={r.id} value={r.id}>{r.nombre}</option>
                                ))}
                            </select>
                        </FormRow>

                        <FormRow label="Rubros adicionales">
                            <div className="grid grid-cols-2 gap-2 mt-1">
                                {rubros?.filter(r => r.id != data.rubro?.id_rubro_principal).map(r => (
                                    <label key={r.id} className="flex items-center gap-2 cursor-pointer">
                                        <input
                                            type="checkbox"
                                            checked={(data.rubro?.id_rubros_adicionales ?? []).includes(r.id)}
                                            onChange={() => toggleRubroAdicional(r.id)}
                                            className="rounded border-gray-300 text-blue-600"
                                        />
                                        <span className="text-sm text-gray-700">{r.nombre}</span>
                                    </label>
                                ))}
                            </div>
                        </FormRow>
                    </div>
                </SectionCard>
            )}

            {/* Tab: Descripción */}
            {activeTab === 'descripcion' && (
                <SectionCard title="Descripción">
                    <div className="flex flex-col gap-5">
                        <FormRow label="Descripción breve" error={errors['descripcion.descripcion']}>
                            <textarea
                                rows={3}
                                value={data.descripcion?.descripcion ?? ''}
                                onChange={e => setData('descripcion', { ...data.descripcion, descripcion: e.target.value })}
                                className={textareaCls}
                                placeholder="Resumen de la actividad de la empresa..."
                            />
                        </FormRow>
                        <FormRow label="Sitio web" error={errors['descripcion.pagina_web']}>
                            <input
                                type="url"
                                value={data.descripcion?.pagina_web ?? ''}
                                onChange={e => setData('descripcion', { ...data.descripcion, pagina_web: e.target.value })}
                                className={inputCls}
                                placeholder="https://www.empresa.com.ar"
                            />
                        </FormRow>
                        <FormRow label="URL del logo" error={errors['descripcion.imagen_logo']}>
                            <input
                                type="text"
                                value={data.descripcion?.imagen_logo ?? ''}
                                onChange={e => setData('descripcion', { ...data.descripcion, imagen_logo: e.target.value })}
                                className={inputCls}
                                placeholder="https://... o ruta local"
                            />
                        </FormRow>
                        <FormRow label="Historia (HTML permitido)" error={errors['descripcion.historia']}>
                            <textarea
                                rows={6}
                                value={data.descripcion?.historia ?? ''}
                                onChange={e => setData('descripcion', { ...data.descripcion, historia: e.target.value })}
                                className={textareaCls + ' font-mono text-xs'}
                                placeholder="<p>Historia de la empresa...</p>"
                            />
                        </FormRow>
                    </div>
                </SectionCard>
            )}

            {/* Tab: Financiero */}
            {activeTab === 'financiero' && (
                <SectionCard title="Datos financieros">
                    <div className="flex flex-col gap-5">
                        <FormRow label="Cotiza en bolsa" error={errors['financiero.cotizacion_bolsa']}>
                            <label className="flex items-center gap-2 cursor-pointer mt-1">
                                <input
                                    type="checkbox"
                                    checked={data.financiero?.cotizacion_bolsa ?? false}
                                    onChange={e => setData('financiero', { ...data.financiero, cotizacion_bolsa: e.target.checked })}
                                    className="rounded border-gray-300 text-blue-600 w-4 h-4"
                                />
                                <span className="text-sm text-gray-700">Sí, cotiza en bolsa</span>
                            </label>
                        </FormRow>
                        <FormRow label="Resultado neto aproximado (USD millones)" error={errors['financiero.resultado_neto_aproximado']}>
                            <input
                                type="number"
                                step="0.01"
                                min="0"
                                value={data.financiero?.resultado_neto_aproximado ?? ''}
                                onChange={e => setData('financiero', { ...data.financiero, resultado_neto_aproximado: e.target.value })}
                                className={inputCls}
                                placeholder="Ej: 250.00"
                            />
                        </FormRow>
                        <FormRow label="URL página financiera" error={errors['financiero.url_pagina_financiera']}>
                            <input
                                type="url"
                                value={data.financiero?.url_pagina_financiera ?? ''}
                                onChange={e => setData('financiero', { ...data.financiero, url_pagina_financiera: e.target.value })}
                                className={inputCls}
                                placeholder="https://..."
                            />
                        </FormRow>
                    </div>
                </SectionCard>
            )}

            {/* Tab: RRHH */}
            {activeTab === 'rrhh' && (
                <SectionCard title="Recursos Humanos">
                    <div className="flex flex-col gap-5">
                        <FormRow label="Cantidad de empleados" error={errors['rrhh.personas_rrhh']}>
                            <input
                                type="number"
                                min="0"
                                value={data.rrhh?.personas_rrhh ?? ''}
                                onChange={e => setData('rrhh', { ...data.rrhh, personas_rrhh: e.target.value })}
                                className={inputCls}
                                placeholder="Ej: 1500"
                            />
                        </FormRow>
                        <FormRow label="LinkedIn" error={errors['rrhh.pagina_linkedin']}>
                            <input
                                type="url"
                                value={data.rrhh?.pagina_linkedin ?? ''}
                                onChange={e => setData('rrhh', { ...data.rrhh, pagina_linkedin: e.target.value })}
                                className={inputCls}
                                placeholder="https://www.linkedin.com/company/..."
                            />
                        </FormRow>
                    </div>
                </SectionCard>
            )}

            {/* Tab: Ubicaciones */}
            {activeTab === 'ubicaciones' && (
                <SectionCard title="Ubicaciones">
                    <div className="flex flex-col gap-4">
                        {(data.ubicaciones ?? []).map((ub, i) => (
                            <div key={i} className="p-4 border border-gray-200 rounded-lg bg-gray-50 flex flex-col gap-3">
                                <div className="flex items-center justify-between">
                                    <span className="text-xs font-semibold text-gray-500 uppercase">Ubicación {i + 1}</span>
                                    <button
                                        type="button"
                                        onClick={() => removeUbicacion(i)}
                                        className="text-xs text-red-500 hover:text-red-700"
                                    >
                                        Eliminar
                                    </button>
                                </div>
                                <input
                                    type="text"
                                    value={ub.ubicacion}
                                    onChange={e => updateUbicacion(i, 'ubicacion', e.target.value)}
                                    className={inputCls}
                                    placeholder="Ej: Buenos Aires, Argentina"
                                />
                                <div className="grid grid-cols-2 gap-3">
                                    <input
                                        type="number"
                                        step="0.0000001"
                                        value={ub.latitud}
                                        onChange={e => updateUbicacion(i, 'latitud', e.target.value)}
                                        className={inputCls}
                                        placeholder="Latitud"
                                    />
                                    <input
                                        type="number"
                                        step="0.0000001"
                                        value={ub.longitud}
                                        onChange={e => updateUbicacion(i, 'longitud', e.target.value)}
                                        className={inputCls}
                                        placeholder="Longitud"
                                    />
                                </div>
                            </div>
                        ))}
                        <button
                            type="button"
                            onClick={addUbicacion}
                            className="w-full py-3 border-2 border-dashed border-gray-300 rounded-lg text-sm text-gray-500 hover:border-blue-400 hover:text-blue-600 transition-colors"
                        >
                            + Agregar ubicación
                        </button>
                    </div>
                </SectionCard>
            )}

            {/* Botones */}
            <div className="flex items-center justify-end gap-3 mt-6">
                <button
                    type="button"
                    onClick={onCancel}
                    className="px-5 py-2 border border-gray-300 text-gray-700 text-sm font-medium rounded-lg hover:bg-gray-50 transition-colors"
                >
                    Cancelar
                </button>
                <button
                    type="submit"
                    className="px-5 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors"
                >
                    {submitLabel}
                </button>
            </div>
        </div>
    )
}
