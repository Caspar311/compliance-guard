import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { apiClient } from '../api/client';
import { SparklesIcon, ArrowPathIcon } from '@heroicons/react/24/solid';

// M3 Styled Components and Constants
const CriticalityLevel = {
    NON_CRITICAL: 'NON_CRITICAL',
    IMPORTANT: 'IMPORTANT',
    ESSENTIAL: 'ESSENTIAL',
} as const;

type CriticalityLevel = (typeof CriticalityLevel)[keyof typeof CriticalityLevel];

interface AssetFormData {
    name: string;
    description: string;
    location: string;
    owner: string;
    criticality: CriticalityLevel;
}

interface AssetFormProps {
    projectId: string;
    onAssetCreated?: () => void;
}

export function AssetForm({ projectId, onAssetCreated }: AssetFormProps) {
    const { register, handleSubmit, watch, setValue, formState: { errors } } = useForm<AssetFormData>({
        defaultValues: {
            criticality: CriticalityLevel.NON_CRITICAL
        }
    });

    const [analyzing, setAnalyzing] = useState(false);
    const description = watch('description');

    const onSubmit = async (data: AssetFormData) => {
        try {
            // Include projectId in the payload
            await apiClient.post('/assets/', { ...data, project_id: projectId });
            alert('Asset erfolgreich erstellt!');
            if (onAssetCreated) {
                onAssetCreated();
            }
            // Optional: Reset form or redirect
        } catch (error) {
            console.error('Error creating asset:', error);
            alert('Fehler beim Erstellen des Assets.');
        }
    };

    const handleAnalyze = async () => {
        if (!description) return;

        setAnalyzing(true);
        try {
            const response = await apiClient.post<string>('/assets/suggest-criticality', { description });
            const rawLevel = response.data as unknown as string;
            setValue('criticality', rawLevel as CriticalityLevel);
        } catch (error) {
            console.error('Analysis failed:', error);
            alert('Fehler bei der KI-Analyse.');
        } finally {
            setTimeout(() => setAnalyzing(false), 500);
        }
    };

    // M3 Filled Input Class
    const inputClass = "block w-full rounded-t-lg border-b-2 border-slate-400 bg-slate-100 px-4 py-3 text-slate-900 focus:border-indigo-600 focus:outline-none focus:ring-0 transition-colors placeholder:text-slate-500 hover:bg-slate-200";
    const labelClass = "block text-xs font-medium text-slate-600 mb-1 ml-1";

    return (
        <div className="bg-white rounded-[2rem] shadow-sm border border-slate-100 p-8 h-full flex flex-col">
            <div className="mb-8">
                <h2 className="text-3xl font-bold text-slate-900 tracking-tight">Create Asset</h2>
                <p className="text-slate-500 mt-2 text-sm leading-relaxed">
                    Erfassen Sie ein neues System für das Compliance-Monitoring.
                </p>
            </div>

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-6 flex-grow">

                {/* Helper for Input Group */}
                <div className="group">
                    <label className={labelClass}>Asset Name</label>
                    <input
                        autoComplete="off"
                        type="text"
                        placeholder="z.B. Core-Server-01"
                        {...register('name', { required: 'Name ist erforderlich' })}
                        className={inputClass}
                    />
                    {errors.name && <p className="text-rose-500 text-xs mt-1 ml-1">{errors.name.message}</p>}
                </div>

                <div className="relative">
                    <div className="flex justify-between items-center">
                        <label className={labelClass}>Beschreibung</label>
                    </div>

                    <div className="relative">
                        <textarea
                            {...register('description')}
                            rows={4}
                            placeholder="Beschreiben Sie die Funktion..."
                            className={inputClass + " resize-none"}
                        />

                        {/* FAB AI Button positioned absolute or relative nearby */}
                        <div className="absolute bottom-3 right-3">
                            <button
                                type="button"
                                onClick={handleAnalyze}
                                disabled={analyzing || !description}
                                className="flex items-center gap-2 bg-indigo-600 hover:bg-indigo-700 disabled:bg-slate-300 disabled:text-slate-500 text-white rounded-full px-4 py-2 shadow-lg transition-all hover:shadow-indigo-500/30 font-medium text-sm"
                            >
                                {analyzing ? (
                                    <ArrowPathIcon className="h-4 w-4 animate-spin" />
                                ) : (
                                    <SparklesIcon className="h-4 w-4" />
                                )}
                                {analyzing ? 'Analysiere...' : 'AI Analyse'}
                            </button>
                        </div>
                    </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                        <label className={labelClass}>Verantwortlicher</label>
                        <input
                            type="text"
                            placeholder="Owner"
                            {...register('owner')}
                            className={inputClass}
                        />
                    </div>
                    <div>
                        <label className={labelClass}>Standort</label>
                        <input
                            type="text"
                            placeholder="Location"
                            {...register('location')}
                            className={inputClass}
                        />
                    </div>
                </div>

                <div>
                    <label className={labelClass}>Kritikalität Level</label>
                    <select
                        {...register('criticality')}
                        className={inputClass}
                    >
                        <option value={CriticalityLevel.NON_CRITICAL}>Non-Critical</option>
                        <option value={CriticalityLevel.IMPORTANT}>Important</option>
                        <option value={CriticalityLevel.ESSENTIAL}>Essential</option>
                    </select>
                </div>

                <div className="pt-4 mt-auto">
                    <button
                        type="submit"
                        className="w-full bg-slate-900 text-white rounded-full py-3.5 px-6 font-medium shadow-lg hover:shadow-xl hover:bg-slate-800 transition-all text-sm uppercase tracking-wide"
                    >
                        Asset Speichern
                    </button>
                </div>

            </form>
        </div>
    );
}
