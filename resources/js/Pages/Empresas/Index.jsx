import { Link, router } from '@inertiajs/react'
import AppLayout from '@/Layouts/AppLayout'
import Pagination from '@/Components/Pagination'
import { useState } from 'react'

export default function Index({ empresas, filters, pertenencias_principales, rubros }) {
    const [search, setSearch] = useState(filters.search ?? '')
    const [rubro, setRubro] = useState(filters.rubro ?? '')
    const [pertenencia, setPertenencia] = useState(filters.pertenencia ?? '')

    function applyFilters(overrides = {}) {
        router.get('/empresas', {
            search: overrides.search ?? search,
            rubro: overrides.rubro ?? rubro,
            pertenencia: overrides.pertenencia ?? pertenencia,
        }, { preserveState: true, replace: true })
    }

    function handleSearch(e) {
        e.preventDefault()
        applyFilters()
    }

    return (
        <AppLayout>
            <div className="flex items-center justify-between mb-6">
                <div>
                    <h1 className="text-2xl font-bold text-gray-900">Empresas</h1>
                    <p className="text-sm text-gray-500 mt-1">
                        {empresas.meta?.total ?? 0} empresas en el sector químico argentino
                    </p>
                </div>
                <Link
                    href="/empresas/create"
                    className="px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors"
                >
                    + Nueva empresa
                </Link>
            </div>

            {/* Filtros */}
            <div className="bg-white rounded-xl border border-gray-200 p-4 mb-6 shadow-sm">
                <form onSubmit={handleSearch} className="flex flex-wrap gap-3 items-end">
                    <div className="flex-1 min-w-48">
                        <label className="block text-xs font-medium text-gray-500 mb-1">Buscar</label>
                        <input
                            type="text"
                            value={search}
                            onChange={e => setSearch(e.target.value)}
                            placeholder="Nombre de empresa..."
                            className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                        />
                    </div>
                    <div className="w-52">
                        <label className="block text-xs font-medium text-gray-500 mb-1">Rubro</label>
                        <select
                            value={rubro}
                            onChange={e => { setRubro(e.target.value); applyFilters({ rubro: e.target.value }) }}
                            className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white"
                        >
                            <option value="">Todos los rubros</option>
                            {rubros?.map(r => (
                                <option key={r.id} value={r.id}>{r.nombre}</option>
                            ))}
                        </select>
                    </div>
                    <div className="w-52">
                        <label className="block text-xs font-medium text-gray-500 mb-1">Pertenencia</label>
                        <select
                            value={pertenencia}
                            onChange={e => { setPertenencia(e.target.value); applyFilters({ pertenencia: e.target.value }) }}
                            className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white"
                        >
                            <option value="">Todas</option>
                            {pertenencias_principales?.map(p => (
                                <option key={p.id} value={p.id}>{p.nombre}</option>
                            ))}
                        </select>
                    </div>
                    <button
                        type="submit"
                        className="px-4 py-2 bg-gray-800 text-white text-sm font-medium rounded-lg hover:bg-gray-900 transition-colors"
                    >
                        Buscar
                    </button>
                    {(search || rubro || pertenencia) && (
                        <button
                            type="button"
                            onClick={() => {
                                setSearch(''); setRubro(''); setPertenencia('')
                                router.get('/empresas', {}, { preserveState: false })
                            }}
                            className="px-3 py-2 text-sm text-gray-500 hover:text-gray-700 underline"
                        >
                            Limpiar
                        </button>
                    )}
                </form>
            </div>

            {/* Tabla */}
            <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
                <table className="w-full text-sm">
                    <thead>
                        <tr className="bg-gray-50 border-b border-gray-200">
                            <th className="text-left px-5 py-3 font-semibold text-gray-600">Empresa</th>
                            <th className="text-left px-5 py-3 font-semibold text-gray-600">Rubro principal</th>
                            <th className="text-left px-5 py-3 font-semibold text-gray-600">Pertenencia</th>
                            <th className="text-right px-5 py-3 font-semibold text-gray-600">Empleados</th>
                            <th className="text-center px-5 py-3 font-semibold text-gray-600">Bolsa</th>
                            <th className="px-5 py-3"></th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-100">
                        {empresas.data?.length === 0 && (
                            <tr>
                                <td colSpan={6} className="text-center py-12 text-gray-400">
                                    No se encontraron empresas
                                </td>
                            </tr>
                        )}
                        {empresas.data?.map(empresa => (
                            <tr key={empresa.id} className="hover:bg-gray-50 transition-colors">
                                <td className="px-5 py-4">
                                    <div className="font-medium text-gray-900">{empresa.nombre}</div>
                                    {empresa.descripcion?.pagina_web && (
                                        <a
                                            href={empresa.descripcion.pagina_web}
                                            target="_blank"
                                            rel="noreferrer"
                                            className="text-xs text-blue-500 hover:underline"
                                        >
                                            {empresa.descripcion.pagina_web.replace(/^https?:\/\//, '')}
                                        </a>
                                    )}
                                </td>
                                <td className="px-5 py-4 text-gray-600">
                                    {empresa.rubro?.rubro_principal?.nombre ?? '—'}
                                </td>
                                <td className="px-5 py-4">
                                    {empresa.pertenencia_principal && (
                                        <span className="inline-block px-2 py-0.5 bg-blue-50 text-blue-700 rounded-full text-xs font-medium">
                                            {empresa.pertenencia_principal.nombre}
                                        </span>
                                    )}
                                </td>
                                <td className="px-5 py-4 text-right text-gray-600">
                                    {empresa.rrhh?.dotacion_formateada ?? '—'}
                                </td>
                                <td className="px-5 py-4 text-center">
                                    {empresa.datos_financieros?.cotizacion_bolsa
                                        ? <span className="text-green-600 font-medium">✓</span>
                                        : <span className="text-gray-300">—</span>
                                    }
                                </td>
                                <td className="px-5 py-4">
                                    <div className="flex items-center justify-end gap-3">
                                        <Link
                                            href={`/empresas/${empresa.id}`}
                                            className="text-blue-600 hover:text-blue-800 font-medium"
                                        >
                                            Ver
                                        </Link>
                                        <Link
                                            href={`/empresas/${empresa.id}/edit`}
                                            className="text-gray-500 hover:text-gray-700"
                                        >
                                            Editar
                                        </Link>
                                        <Link
                                            href={`/empresas/${empresa.id}`}
                                            method="delete"
                                            as="button"
                                            onClick={e => { if (!confirm(`¿Eliminar ${empresa.nombre}?`)) e.preventDefault() }}
                                            className="text-red-500 hover:text-red-700"
                                        >
                                            Eliminar
                                        </Link>
                                    </div>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            <Pagination links={empresas.meta?.links} />
        </AppLayout>
    )
}
