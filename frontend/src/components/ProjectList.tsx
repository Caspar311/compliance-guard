import { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import { projectsApi, standardsApi, type Project, type Standard } from '../api/client';
import { PlusIcon, FolderIcon, CalendarIcon } from '@heroicons/react/24/outline';

interface ProjectListProps {
    onSelectProject: (projectId: string) => void;
}

export function ProjectList({ onSelectProject }: ProjectListProps) {
    const [projects, setProjects] = useState<Project[]>([]);
    const [standards, setStandards] = useState<Standard[]>([]);
    const [isModalOpen, setIsModalOpen] = useState(false);

    const { register, handleSubmit, reset } = useForm<{ name: string; standard_id: string }>();

    useEffect(() => {
        loadProjects();
        loadStandards();
    }, []);

    const loadProjects = async () => {
        try {
            const data = await projectsApi.getAll();
            setProjects(data);
        } catch (e) {
            console.error(e);
        }
    };

    const loadStandards = async () => {
        try {
            const data = await standardsApi.getAll();
            setStandards(data);
        } catch (e) {
            console.error("Failed to load standards", e);
        }
    };

    const onSubmit = async (data: { name: string; standard_id: string }) => {
        try {
            // Find the selected standard name for fallback/display if backend still needs framework string
            const selectedStd = standards.find(s => s.id === data.standard_id);

            await projectsApi.create({
                name: data.name,
                framework: selectedStd ? selectedStd.name : 'Custom',
                standard_id: data.standard_id
            });

            setIsModalOpen(false);
            reset();
            loadProjects();
        } catch (e) {
            console.error(e);
            alert('Fehler beim Erstellen des Projekts');
        }
    };

    return (
        <div>
            <div className="flex justify-between items-center mb-8">
                <div>
                    <h2 className="text-3xl font-bold text-slate-800">Meine Projekte</h2>
                    <p className="text-slate-500 mt-1">Wählen Sie ein Projekt oder erstellen Sie ein neues.</p>
                </div>
                <button
                    onClick={() => setIsModalOpen(true)}
                    className="bg-indigo-600 hover:bg-indigo-700 text-white px-5 py-2.5 rounded-xl font-medium flex items-center gap-2 shadow-lg shadow-indigo-200 transition-all active:scale-95"
                >
                    <PlusIcon className="h-5 w-5" />
                    Neues Projekt
                </button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {projects.map((project) => (
                    <div
                        key={project.id}
                        onClick={() => onSelectProject(project.id)}
                        className="group bg-white p-6 rounded-3xl border border-slate-100 shadow-sm hover:shadow-xl hover:-translate-y-1 transition-all cursor-pointer relative overflow-hidden"
                    >
                        <div className="absolute top-0 right-0 p-6 opacity-10 group-hover:opacity-20 transition-opacity">
                            <FolderIcon className="h-24 w-24 text-indigo-600" />
                        </div>

                        <div className="relative z-10">
                            <span className="inline-block bg-indigo-50 text-indigo-700 text-xs font-semibold px-2.5 py-1 rounded-lg mb-3">
                                {project.framework || 'Custom'}
                            </span>
                            <h3 className="text-xl font-bold text-slate-800 mb-2 truncate">{project.name}</h3>
                            <p className="text-slate-500 text-sm line-clamp-2 h-10">
                                {project.description || 'Keine Beschreibung verfügbar.'}
                            </p>

                            <div className="mt-6 flex items-center text-slate-400 text-xs">
                                <CalendarIcon className="h-4 w-4 mr-1.5" />
                                {new Date(project.created_at).toLocaleDateString()}
                            </div>
                        </div>
                    </div>
                ))}
            </div>

            {isModalOpen && (
                <div className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm z-50 flex items-center justify-center p-4">
                    <div className="bg-white rounded-3xl p-8 max-w-md w-full shadow-2xl animate-in fade-in zoom-in duration-200">
                        <h3 className="text-xl font-bold text-slate-800 mb-6">Neues Projekt erstellen</h3>
                        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
                            <div>
                                <label className="block text-sm font-medium text-slate-600 mb-1">Projektname</label>
                                <input
                                    {...register('name', { required: true })}
                                    className="w-full rounded-xl border-slate-200 bg-slate-50 px-4 py-2.5 focus:ring-2 focus:ring-indigo-500 transition-all border outline-none"
                                    placeholder="z.B. Audit 2026"
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-slate-600 mb-1">Standard / Framework</label>
                                <select
                                    {...register('standard_id', { required: true })}
                                    className="w-full rounded-xl border-slate-200 bg-slate-50 px-4 py-2.5 focus:ring-2 focus:ring-indigo-500 transition-all border outline-none appearance-none"
                                >
                                    <option value="">Bitte wählen...</option>
                                    {standards.map(std => (
                                        <option key={std.id} value={std.id}>{std.name} ({std.version})</option>
                                    ))}
                                    <option value="custom">Ohne Standard (Custom)</option>
                                </select>
                            </div>

                            <div className="flex justify-end gap-3 mt-8">
                                <button
                                    type="button"
                                    onClick={() => setIsModalOpen(false)}
                                    className="px-4 py-2 text-slate-500 hover:bg-slate-50 rounded-lg transition-colors"
                                >
                                    Abbrechen
                                </button>
                                <button
                                    type="submit"
                                    className="bg-indigo-600 text-white px-6 py-2 rounded-xl font-medium hover:bg-indigo-700 transition-colors shadow-lg shadow-indigo-200"
                                >
                                    Erstellen
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
}
