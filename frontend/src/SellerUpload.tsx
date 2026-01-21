import React, { useState } from 'react';

const SellerUpload: React.FC = () => {
  const [image, setImage] = useState<File | null>(null);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [aiTitle, setAiTitle] = useState('');
  const [aiDescription, setAiDescription] = useState('');
  const [aiCategory, setAiCategory] = useState('');
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [bgRemovedPreview, setBgRemovedPreview] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleImageChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setImage(file);
      const reader = new FileReader();
      reader.onload = () => setImagePreview(reader.result as string);
      reader.readAsDataURL(file);
    }
  };

  const handleGenerate = async () => {
    if (!image) {
      alert('Please select an image');
      return;
    }
    setLoading(true);
    const formData = new FormData();
    formData.append('image', image);

    try {
      const response = await fetch('http://localhost:5000/generate', {
        method: 'POST',
        body: formData,
      });
      const data = await response.json();
      if (response.ok) {
        setTitle(data.title);
        setDescription(data.description);
        setAiTitle(data.ai_title);
        setAiDescription(data.ai_description);
        setAiCategory(data.ai_category);
        setBgRemovedPreview(data.bg_removed_image);
      } else {
        alert(data.error);
      }
    } catch (error) {
      console.error('Error:', error);
      alert('Failed to generate content');
    }
    setLoading(false);
  };

  const handleSubmit = () => {
    // For now, just log the data
    console.log('Title:', title);
    console.log('Description:', description);
    console.log('Image:', image?.name);
    alert('Product submitted!');
  };

  return (
    <div style={{ maxWidth: '600px', margin: 'auto', padding: '20px' }}>
      <h2>Seller Product Upload</h2>
      <div>
        <label>Product Image:</label>
        <input type="file" accept="image/*" onChange={handleImageChange} />
        {imagePreview && <img src={imagePreview} alt="Original Preview" style={{ maxWidth: '200px', marginTop: '10px' }} />}
        {bgRemovedPreview && <img src={bgRemovedPreview} alt="Background Removed" style={{ maxWidth: '200px', marginTop: '10px', marginLeft: '10px' }} />}
      </div>
      <div style={{ marginTop: '20px' }}>
        <label>Title:</label>
        <input
          type="text"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          style={{ width: '100%', padding: '8px' }}
        />
      </div>
      <div style={{ marginTop: '20px' }}>
        <label>Description:</label>
        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          rows={4}
          style={{ width: '100%', padding: '8px' }}
        />
      </div>
      <div style={{ marginTop: '20px' }}>
        <label>AI API Title:</label>
        <input
          type="text"
          value={aiTitle}
          readOnly
          style={{ width: '100%', padding: '8px', backgroundColor: '#f5f5f5' }}
        />
      </div>
      <div style={{ marginTop: '20px' }}>
        <label>AI API Description:</label>
        <textarea
          value={aiDescription}
          readOnly
          rows={4}
          style={{ width: '100%', padding: '8px', backgroundColor: '#f5f5f5' }}
        />
      </div>
      <div style={{ marginTop: '20px' }}>
        <label>Category:</label>
        <input
          type="text"
          value={aiCategory}
          readOnly
          style={{ width: '100%', padding: '8px', backgroundColor: '#f5f5f5' }}
        />
      </div>
      <div style={{ marginTop: '20px' }}>
        <button onClick={handleGenerate} disabled={loading} style={{ marginRight: '10px' }}>
          {loading ? 'Generating...' : 'Generate Title & Description'}
        </button>
        <button onClick={handleSubmit}>Submit Product</button>
      </div>
    </div>
  );
};

export default SellerUpload;
