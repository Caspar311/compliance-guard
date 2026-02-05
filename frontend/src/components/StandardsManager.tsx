import { useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { standardsApi, type Standard } from '../api/client';
import { ArrowUpTrayIcon, DocumentTextIcon, CheckBadgeIcon } from '@heroicons/react/24/solid';

export function StandardsManager() {
    const [standards, setStandards] = useState<Standard[]>([]);
    const [uploading, setUploading] = useState(false);
    const { register, handleSubmit, reset } = useForm<{ name: string; version: string; file: FileList }>();

    const fetchStandards = async () => {
        try {
            const data = await standardsApi.getAll();
            setStandards(data);
        } catch (error) {
            console.error('Failed to load standards', error);
        }
    };

    useEffect(() => {
        fetchStandards();
    }, []);

    const onSubmit = async (data: { name: string; version: string; file: FileList }) => {
        if (!data.file || data.file.length === 0) return;

        setUploading(true);
        try {
            await standardsApi.import(data.file[0], data.name, data.version);
            alert('Standard erfolgreich importiert!');
            reset();
            fetchStandards();
        } catch (error) {
            console.error('Import failed', error);
            alert('Fehler beim Importieren.');
        } finally {
            setUploading(false);
        }
    };

    return (
        <div className="space-y-8">
            <h2 className="text-2xl font-bold text-slate-800">Standards Bibliothek</h2>

            {/* Import Area */}
            <div className="bg-white rounded-3xl p-6 shadow-sm border border-slate-100">
                <div className="flex items-center gap-3 mb-4">
                    <ArrowUpTrayIcon className="h-6 w-6 text-indigo-600" />
                    <h3 className="text-lg font-semibold text-slate-700">Neuen Standard importieren (CSV)</h3>
                </div>

                <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div>
                            <label className="block text-sm font-medium text-slate-600 mb-1">Name (z.B. BSI IT-Grundschutz)</label>
                            <input
                                {...register('name', { required: true })}
                                className="w-full rounded-xl border-slate-200 bg-slate-50 px-4 py-2 focus:ring-2 focus:ring-indigo-500 transition-all border outline-none"
                                placeholder="Name des Standards"
                            />
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-slate-600 mb-1">Version (z.B. 2024)</label>
                            <input
                                {...register('version', { required: true })}
                                className="w-full rounded-xl border-slate-200 bg-slate-50 px-4 py-2 focus:ring-2 focus:ring-indigo-500 transition-all border outline-none"
                                placeholder="Version"
                            />
                        </div>
                    </div>

                    <div>
                        <label className="block text-sm font-medium text-slate-600 mb-1">CSV Datei (BSI Format)</label>
                        <input
                            type="file"
                            accept=".csv"
                            {...register('file', { required: true })}
                            className="block w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100"
                        />
                        <p className="text-xs text-slate-400 mt-1">Erwartete Spalten: "Baustein", "Anforderung", "Anforderungstext"</p>
                    </div>

                    <button
                        disabled={uploading}
                        className="bg-indigo-600 hover:bg-indigo-700 text-white px-6 py-2 rounded-xl font-medium transition-colors shadow-lg shadow-indigo-200 disabled:opacity-50"
                    >
                        {uploading ? 'Importiere...' : 'Standard Importieren'}
                    </button>
                </form>
            </div>

            {/* List Area */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {standards.map(std => (
                    <div key={std.id} className="bg-white rounded-3xl p-6 shadow-sm border border-slate-100 hover:shadow-md transition-shadow">
                        <div className="flex items-start justify-between">
                            <div>
                                <h4 className="font-bold text-slate-800">{std.name}</h4>
                                <span className="inline-block bg-slate-100 text-slate-600 text-xs px-2 py-1 rounded-full mt-1">v{std.version}</span>
                            </div>
                            <DocumentTextIcon className="h-8 w-8 text-slate-300" />
                        </div>
                        <p className="text-sm text-slate-500 mt-4 line-clamp-2">{std.description || 'Keine Beschreibung'}</p>
                        <div className="mt-4 flex items-center gap-2 text-xs text-indigo-600 font-medium">
                            <CheckBadgeIcon className="h-4 w-4" />
                            Verfügbar für Projekte
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
