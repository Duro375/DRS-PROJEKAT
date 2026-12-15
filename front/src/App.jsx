import { useState, useEffect } from 'react'
import { LoginForm } from '../components/auth/LoginForm';

function App() {
  const [test, setTest] = useState([])
  const [slika, setSlika] = useState("");
  const [slikaUpload, setSlikaUpload] = useState("");

  useEffect(() => {
    // obican api poziv
    fetch("/api/test")
      .then((res) => {
        if (!res.ok) console.error("greskaaaaaaaaaaaaaa")
        return res.json();
      })
      .then((data) => setTest(data.test))
      .catch((err) => console.error(err));
    
    // kako sliku povuci
    fetch("/api/testImage")
      .then((res) => {
        if (!res.ok){ 
          console.log("Greskaaaaaaaaaaaaaa");
          return "-"
        }
        return res.json();
      })
      .then((data) =>{ 
        setSlika(data.image_url)
        console.log("Prosledjena slika: ");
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
    if (!res.ok) return console.error("Upload nije uspeo");

    const data = await res.json();
    setSlikaUpload(data.image_url);
  }
  return (
  /*<div>
    {test.map((red, i) => (
      <p key={i}>{red}</p>
    ))}

    <div>
      {slika && <img src={slika} alt="Tri psa" width={400} crossOrigin="anonymous" />}
    </div>

    <div>
      <input type="file" accept="image/*" onChange={posalji} />
      {slikaUpload && <img src={slikaUpload} alt="Uploadovana slika" width={400} crossOrigin="anonymous" />}
    </div>

    
  </div>*/
  <main class="login-page">
    <LoginForm />
  </main>
  
  )
}

export default App
