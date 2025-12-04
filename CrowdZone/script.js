/* ===== FORM TOGGLE ===== */
function showSignin() {
    document.getElementById('signupBox').classList.add('hidden');
    document.getElementById('signinBox').classList.remove('hidden');
}

function showSignup() {
    document.getElementById('signinBox').classList.add('hidden');
    document.getElementById('signupBox').classList.remove('hidden');
}

/* ===== NEON GRID ===== */
const grid = document.getElementById("gridCanvas");
const gctx = grid.getContext("2d");

function resizeGrid() {
    grid.width = window.innerWidth;
    grid.height = window.innerHeight;
}
resizeGrid();

function drawGrid() {
    gctx.clearRect(0, 0, grid.width, grid.height);
    gctx.strokeStyle = "rgba(0,200,255,0.18)";
    gctx.lineWidth = 1;

    const spacing = 45;

    for (let x = 0; x < grid.width; x += spacing) {
        gctx.beginPath();
        gctx.moveTo(x, 0);
        gctx.lineTo(x, grid.height);
        gctx.stroke();
    }

    for (let y = 0; y < grid.height; y += spacing) {
        gctx.beginPath();
        gctx.moveTo(0, y);
        gctx.lineTo(grid.width, y);
        gctx.stroke();
    }

    requestAnimationFrame(drawGrid);
}
drawGrid();

/* ===== PARTICLES ===== */
const particleCanvas = document.getElementById("particleCanvas");
const pctx = particleCanvas.getContext("2d");

function resizeParticles() {
    particleCanvas.width = window.innerWidth;
    particleCanvas.height = window.innerHeight;
}
resizeParticles();

let particles = Array.from({ length: 80 }, () => ({
    x: Math.random() * particleCanvas.width,
    y: Math.random() * particleCanvas.height,
    size: Math.random() * 3 + 1,
    speed: Math.random() * 0.8 + 0.2
}));

function animateParticles() {
    pctx.clearRect(0, 0, particleCanvas.width, particleCanvas.height);
    pctx.fillStyle = "rgba(0,255,255,0.9)";

    particles.forEach(p => {
        pctx.beginPath();
        pctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        pctx.fill();

        p.y -= p.speed;
        if (p.y < -10) {
            p.y = particleCanvas.height + 10;
            p.x = Math.random() * particleCanvas.width;
        }
    });

    requestAnimationFrame(animateParticles);
}
animateParticles();
/* ========= SUPABASE DATABASE LOGIN ========= */
const supabaseUrl = "https://nldiqwhwcbrrimfditvs.supabase.co";
const supabaseKey =
"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5sZGlxd2h3Y2JycmltZmRpdHZzIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjQ4NDg2MzMsImV4cCI6MjA4MDQyNDYzM30.937RgFMNKhvJJowh7AqW4ydL2A4xwtKLtjzc5KWlAVA";

const { createClient } = supabase;
const supabaseClient = createClient(supabaseUrl, supabaseKey);

/* SIGN UP — Insert into custom 'users' table */
document.getElementById("signupForm").addEventListener("submit", async (e) => {
    e.preventDefault();

    const username = document.getElementById("signupUsername").value;
    const email = document.getElementById("signupEmail").value;
    const password = document.getElementById("signupPassword").value;

    const { data, error } = await supabaseClient
        .from("users")
        .insert([{ email, password, username }]);

    if (error) {
        alert("Signup error: " + error.message);
        return;
    }

    alert("Account created successfully! Now sign in.");
    showSignin();
});

/* SIGN IN — Check user in 'users' table */
document.getElementById("signinForm").addEventListener("submit", async (e) => {
    e.preventDefault();

    const email = document.getElementById("signinEmail").value;
    const password = document.getElementById("signinPassword").value;

    const { data, error } = await supabaseClient
        .from("users")
        .select("*")
        .eq("email", email)
        .eq("password", password)
        .single();

    if (error || !data) {
        alert("Incorrect email or password.");
        return;
    }

    // Save session locally
    localStorage.setItem("currentUser", JSON.stringify(data));

    window.location.href = "index.html";
});
