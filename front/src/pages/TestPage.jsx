import { useState, useEffect } from 'react'

export default function TestPage() {
  const [test, setTest] = useState([])
  const [slika, setSlika] = useState("");
  const [slikaUpload, setSlikaUpload] = useState("");

  useEffect(() => {
    // obican api poziv
    fetch("/api/test")
      .then((res) => {
        if (!res.ok) console.error("Request failed")
        return res.json();
      })
      .then((data) => setTest(data.test))
      .catch((err) => console.error(err));
    
    // kako sliku povuci
    fetch("/api/testImage")
      .then((res) => {
        if (!res.ok){ 
          console.log("Failed to load the image");
          return "-"
        }
        return res.json();
      })
      .then((data) =>{ 
        setSlika(data.image_url)
        console.log("Image URL:");
        console.log(data.image_url);
      })
      .catch((err) => console.error(err));
  }, []);

  // primer slanja slike
  async function posalji(e) {
    const fajl = e.target.files[0];
    if (!fajl) return;

    const forma = new FormData();
    forma.append("slika", fajl);   // isto ime kao u Flask-u

    const res = await fetch("/api/upload", { method: "POST", body: forma });
    if (!res.ok) return console.error("Image upload failed");

    const data = await res.json();
    setSlikaUpload(data.image_url);
  }
  return (
  <div>
    {test.map((red, i) => (
      <p key={i}>{red}</p>
    ))}

    <div>
      {slika && <img src={slika} alt="Three dogs" width={400} crossOrigin="anonymous" />}
    </div>

    <div>
      <input type="file" accept="image/*" onChange={posalji} />
      {slikaUpload && <img src={slikaUpload} alt="Uploaded image" width={400} crossOrigin="anonymous" />}
    </div>
  </div>
  
  )
}
