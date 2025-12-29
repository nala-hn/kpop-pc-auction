const CLOUD_NAME = "dssz2zhip";
const UPLOAD_PRESET = "kpop_auction_preset";

export const uploadImage = async (file: File): Promise<string> => {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("upload_preset", "kpop_auction_preset");

    const response = await fetch(
        `https://api.cloudinary.com/v1_1/dssz2zhip/image/upload`,
        { 
            method: "POST", 
            body: formData 
        }
    );

    if (!response.ok) {
        const errorDetail = await response.json();
        console.error("Cloudinary Error:", errorDetail);
        throw new Error(errorDetail.error?.message || "Gagal ke Cloudinary");
    }
    
    const data = await response.json();
    return data.secure_url;
};