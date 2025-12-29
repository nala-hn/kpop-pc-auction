import React, { useState } from 'react';
import { uploadImage } from '../services/cloudinary';
import axios from 'axios';

const AddPhotocard = () => {
    const [name, setName] = useState("");
    const [groupId, setGroupId] = useState(1);
    const [file, setFile] = useState<File | null>(null);
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!file) return;

        setLoading(true);
        try {
            const imageUrl = await uploadImage(file);

            await axios.post("http://localhost:8000/photocards", {
                name: name,
                group_id: groupId,
                image_url: imageUrl,
                rarity_id: 1
            });

            alert("Photocard berhasil didaftarkan!");
        } catch (error) {
            console.error(error);
            alert("Terjadi kesalahan.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="max-w-md mx-auto mt-10 p-6 bg-white rounded-2xl shadow-xl border border-pink-100">
            <h2 className="text-2xl font-bold text-pink-600 mb-6">List New Photocard</h2>
            <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                    <label className="block text-sm font-medium">Nama Photocard</label>
                    <input type="text" className="w-full p-2 border rounded-lg" 
                           onChange={(e) => setName(e.target.value)} required />
                </div>
                <div>
                    <label className="block text-sm font-medium">Foto PC</label>
                    <input type="file" accept="image/*" className="w-full" 
                           onChange={(e) => setFile(e.target.files![0])} required />
                </div>
                <button type="submit" disabled={loading}
                        className="w-full bg-pink-500 text-white py-3 rounded-xl font-bold hover:bg-pink-600 transition">
                    {loading ? "Uploading..." : "Daftarkan PC"}
                </button>
            </form>
        </div>
    );
};

export default AddPhotocard;