// =========================================
// COMA - Theme Management
// =========================================

function refreshIcons() {
    if (window.lucide) {
        lucide.createIcons();
    }
}

function applyTheme(theme) {

    document.documentElement.setAttribute(
        "data-theme",
        theme
    );

    const themeButton = document.getElementById(
        "theme-toggle"
    );

    if (themeButton) {

        const icon = theme === "dark"
            ? "sun"
            : "moon";

        themeButton.innerHTML = `
            <i data-lucide="${icon}"></i>
        `;

    }

    localStorage.setItem("coma-theme", theme);

    refreshIcons();
}


// Mengambil tema yang terakhir digunakan
const savedTheme = localStorage.getItem("coma-theme");

applyTheme(
    savedTheme === "light" ? "light" : "dark"
);


// Mengganti tema
const themeToggle = document.getElementById(
    "theme-toggle"
);

if (themeToggle) {

    themeToggle.addEventListener("click", () => {

        const currentTheme =
            document.documentElement.getAttribute(
                "data-theme"
            );

        const nextTheme = currentTheme === "dark"
            ? "light"
            : "dark";

        applyTheme(nextTheme);

    });

}


// =========================================
// Show / Hide API Key
// =========================================

const apiKeyInput = document.getElementById(
    "api-key"
);

const passwordToggle = document.getElementById(
    "toggle-password"
);

if (passwordToggle && apiKeyInput) {

    passwordToggle.addEventListener("click", () => {

        const isHidden =
            apiKeyInput.type === "password";

        apiKeyInput.type = isHidden
            ? "text"
            : "password";

        passwordToggle.innerHTML = `
            <i data-lucide="${
                isHidden ? "eye-off" : "eye"
            }"></i>
        `;

        passwordToggle.setAttribute(
            "aria-label",
            isHidden
                ? "Sembunyikan API Key"
                : "Tampilkan API Key"
        );

        refreshIcons();

    });

}


// =========================================
// Connection Form
// =========================================

const connectionForm = document.getElementById(
    "connection-form"
);

const connectButton = document.getElementById(
    "connect-button"
);

const buttonText = document.getElementById(
    "button-text"
);

const buttonIcon = document.getElementById(
    "button-icon"
);

const loadingSpinner = document.getElementById(
    "loading-spinner"
);

const alertBox = document.getElementById(
    "connection-alert"
);

const statusDot = document.getElementById(
    "status-dot"
);

const statusText = document.getElementById(
    "connection-status-text"
);


// Menampilkan notifikasi
function showAlert(message, type) {

    alertBox.textContent = message;

    alertBox.className = `alert ${type}`;

}


// Menyembunyikan notifikasi
function hideAlert() {

    alertBox.className = "alert hidden";

    alertBox.textContent = "";

}


// Mengatur indikator status
function updateStatus(message, state = "") {

    statusDot.className = `status-dot ${state}`;

    statusText.textContent = message;

}


// Mengatur loading tombol
function setLoading(isLoading) {

    connectButton.disabled = isLoading;

    apiKeyInput.readOnly = isLoading;

    passwordToggle.disabled = isLoading;

    document.getElementById(
        "platform"
    ).disabled = isLoading;

    if (isLoading) {

        buttonText.textContent =
            "Memvalidasi API...";

        buttonIcon.classList.add("hidden");

        loadingSpinner.classList.remove("hidden");

        updateStatus(
            "Sedang menghubungkan API",
            "connecting"
        );

    } else {

        buttonText.textContent =
            "Validasi & Hubungkan";

        buttonIcon.classList.remove("hidden");

        loadingSpinner.classList.add("hidden");

    }

}


// =========================================
// API Validation
// =========================================

if (connectionForm) {

    connectionForm.addEventListener(
        "submit",

        async (event) => {

            event.preventDefault();

            hideAlert();

            const platform = document.getElementById(
                "platform"
            ).value;

            const apiKey = apiKeyInput.value.trim();

            if (!apiKey) {

                showAlert(
                    "API Key tidak boleh kosong.",
                    "error"
                );

                return;

            }

            setLoading(true);

            let connected = false;

            const controller = new AbortController();

            const timeout = setTimeout(
                () => controller.abort(),
                30000
            );

            try {

                const response = await fetch(
                    "/api/connect",
                    {
                        method: "POST",

                        headers: {
                            "Content-Type": "application/json"
                        },

                        credentials: "same-origin",

                        signal: controller.signal,

                        body: JSON.stringify({
                            platform: platform,
                            api_key: apiKey
                        })
                    }
                );

                const result = await response.json();

                if (response.ok && result.success) {

                    connected = true;

                    showAlert(
                        result.message,
                        "success"
                    );

                    updateStatus(
                        "YouTube API berhasil terhubung",
                        "connected"
                    );

                    // Menghapus API Key dari kolom input
                    apiKeyInput.value = "";

                    buttonText.textContent =
                        "Berhasil terhubung";

                    loadingSpinner.classList.add(
                        "hidden"
                    );

                    // Membuka dashboard
                    setTimeout(() => {

                        window.location.assign(
                            "/dashboard"
                        );

                    }, 800);

                } else {

                    showAlert(
                        result.message ||
                        "API Key gagal divalidasi.",
                        "error"
                    );

                    updateStatus(
                        "Koneksi API gagal",
                        "failed"
                    );

                }

            } catch (error) {

                const message =
                    error.name === "AbortError"
                    ? "Validasi melebihi batas waktu. Coba kembali."
                    : "Gagal menghubungi server COMA.";

                showAlert(message, "error");

                updateStatus(
                    "Koneksi gagal",
                    "failed"
                );

            } finally {

                clearTimeout(timeout);

                if (!connected) {
                    setLoading(false);
                }

            }

        }
    );

}


// Menampilkan ikon saat halaman dimuat
refreshIcons();

// =========================================
// COMA - Dashboard Controller
// =========================================

if (document.body.classList.contains("dashboard-body")) {

    let analysisData = null;
    let currentPage = "overview";
    let busy = false;

    let activeFilters = {
        keyword: "",
        search_column: "original",
        min_likes: 0,
        sort_by: "Terbaru"
    };

    const pageNames = {
        overview: "Overview",
        comments: "Comments",
        preprocessing: "Preprocessing",
        wordcloud: "Word Cloud",
        frequency: "Word Frequency",
        bow: "Bag of Words",
        tfidf: "TF-IDF",
        dataset: "Dataset",
        settings: "API Connection"
    };

    const $ = (id) => document.getElementById(id);

    const formatNumber = (number) =>
        new Intl.NumberFormat("id-ID").format(number);


    // =====================================
    // API REQUEST
    // =====================================

    async function apiRequest(url, options = {}) {

        const response = await fetch(url, {
            credentials: "same-origin",
            ...options
        });

        if (response.status === 401) {

            window.location.assign("/");

            throw new Error("Sesi sudah tidak aktif.");
        }

        const result = await response.json();

        if (!response.ok || result.success === false) {

            throw new Error(
                result.message || "Permintaan gagal."
            );
        }

        return result;
    }


    // =====================================
    // NOTIFICATION
    // =====================================

    function notify(message, type = "success") {

        const alert = $("dashboard-alert");

        alert.textContent = message;
        alert.className = `alert ${type}`;

        window.scrollTo({
            top: 0,
            behavior: "smooth"
        });
    }


    function clearNotification() {

        $("dashboard-alert").className = "alert hidden";
    }


    function setBusy(value, message = "") {

        busy = value;

        $("loading-panel").classList.toggle("hidden", !value);

        $("loading-description").textContent = message;

        $("analyze-button").disabled = value;
        $("import-button").disabled = value;
        $("export-button").disabled = value || !analysisData;
        $("export-filtered-button").disabled = value || !analysisData;

        $("video-url").readOnly = value;
        $("max-comments").readOnly = value;
    }


    // =====================================
    // SIDEBAR NAVIGATION
    // =====================================

    function openPage(page) {

        if (!pageNames[page]) return;

        currentPage = page;

        document.querySelectorAll(".dashboard-page")
            .forEach(section => {
                section.classList.remove("active");
            });

        document.querySelectorAll(".nav-item[data-page]")
            .forEach(button => {

                button.classList.toggle(
                    "active",
                    button.dataset.page === page
                );
            });

        $(`page-${page}`).classList.add("active");

        $("breadcrumb-title").textContent = pageNames[page];

        $("sidebar").classList.remove("open");
        $("sidebar-overlay").classList.remove("active");

        if (
            ["comments", "preprocessing", "dataset"].includes(page)
        ) {

            loadComments(page, 1);
        }

        window.scrollTo({ top: 0 });
    }


    document.querySelectorAll(".nav-item[data-page]")
        .forEach(button => {

            button.addEventListener("click", () => {
                openPage(button.dataset.page);
            });
        });


    $("mobile-menu").addEventListener("click", () => {

        $("sidebar").classList.toggle("open");
        $("sidebar-overlay").classList.toggle("active");
    });


    $("sidebar-overlay").addEventListener("click", () => {

        $("sidebar").classList.remove("open");
        $("sidebar-overlay").classList.remove("active");
    });


    // =====================================
    // SAFE TABLE RENDERING
    // =====================================

    function renderEmpty(container, message) {

        container.replaceChildren();

        const element = document.createElement("div");

        element.className = "empty-state";
        element.textContent = message;

        container.appendChild(element);
    }


    function renderTable(container, headers, rows, matrix = false) {

        container.replaceChildren();

        if (!rows.length) {

            renderEmpty(container, "Tidak ada data untuk ditampilkan.");

            return;
        }

        const table = document.createElement("table");

        table.className = matrix
            ? "data-table matrix"
            : "data-table";

        const thead = document.createElement("thead");
        const headerRow = document.createElement("tr");

        headers.forEach(header => {

            const th = document.createElement("th");

            th.textContent = header;

            headerRow.appendChild(th);
        });

        thead.appendChild(headerRow);

        table.appendChild(thead);

        const tbody = document.createElement("tbody");

        rows.forEach(row => {

            const tr = document.createElement("tr");

            row.forEach(value => {

                const td = document.createElement("td");

                if (Array.isArray(value)) {

                    td.textContent = value.join(", ");

                } else {

                    td.textContent = value ?? "";
                }

                if (String(value ?? "").length > 80) {

                    td.classList.add("long-text");
                }

                tr.appendChild(td);
            });

            tbody.appendChild(tr);
        });

        table.appendChild(tbody);
        container.appendChild(table);
    }


    // =====================================
    // PAGINATION
    // =====================================

    function renderPagination(container, page, totalPages, callback) {

        container.replaceChildren();

        const previous = document.createElement("button");

        previous.className = "dashboard-button";
        previous.textContent = "Sebelumnya";
        previous.disabled = page <= 1;

        previous.addEventListener("click", () => {
            callback(page - 1);
        });

        const info = document.createElement("span");

        info.textContent = `Halaman ${page} dari ${totalPages}`;

        const next = document.createElement("button");

        next.className = "dashboard-button";
        next.textContent = "Selanjutnya";
        next.disabled = page >= totalPages;

        next.addEventListener("click", () => {
            callback(page + 1);
        });

        container.append(previous, info, next);
    }


    // =====================================
    // VIDEO AND STATISTICS
    // =====================================

    function renderStatistics(data) {

        const stats = data.statistics;
        const video = data.video_info;

        $("stat-comments").textContent =
            formatNumber(stats.total_comments);

        $("stat-processed").textContent =
            formatNumber(stats.processed_comments);

        $("stat-words").textContent =
            formatNumber(stats.unique_words);

        $("stat-likes").textContent =
            formatNumber(stats.total_likes);

        $("video-title").textContent = video.title;
        $("video-channel").textContent = video.channel;

        $("video-views").textContent =
            formatNumber(video.views);

        $("video-total-comments").textContent =
            formatNumber(video.total_comments);

        $("video-info").classList.remove("hidden");
    }


    // =====================================
    // VISUALIZATION
    // =====================================

    function renderImage(imageId, emptyId, base64Image) {

        const image = $(imageId);
        const empty = $(emptyId);

        if (!base64Image) {

            image.removeAttribute("src");

            image.classList.add("hidden");
            empty.classList.remove("hidden");

            return;
        }

        image.src = `data:image/png;base64,${base64Image}`;

        image.classList.remove("hidden");
        empty.classList.add("hidden");
    }


    function renderVisualizations(data) {

        renderImage(
            "overview-wordcloud",
            "overview-cloud-empty",
            data.wordcloud
        );

        renderImage(
            "full-wordcloud",
            "full-cloud-empty",
            data.wordcloud
        );

        renderImage(
            "overview-frequency",
            "overview-frequency-empty",
            data.frequency_chart
        );

        renderImage(
            "full-frequency",
            "full-frequency-empty",
            data.frequency_chart
        );

        $("download-wordcloud").disabled = !data.wordcloud;

        renderTable(
            $("frequency-table"),
            ["No.", "Kata", "Frekuensi"],
            data.word_frequency.map((item, index) => [
                index + 1,
                item.word,
                item.frequency
            ])
        );

        renderTable(
            $("top-tfidf-table"),
            ["No.", "Kata", "Total Bobot"],
            data.top_tfidf.map((item, index) => [
                index + 1,
                item.word,
                Number(item.score).toFixed(4)
            ])
        );
    }


    // =====================================
    // MATRIX BOW & TF-IDF
    // =====================================

    function renderMatrix(type, page = 1) {

        if (!analysisData) return;

        const matrix = analysisData[type];

        $(`${type}-dimensions`).textContent =
            `${matrix.shape[0]} × ${matrix.shape[1]}`;

        const perPage = 20;

        const totalPages = Math.max(
            1,
            Math.ceil(matrix.rows.length / perPage)
        );

        const start = (page - 1) * perPage;

        const end = start + perPage;

        const rows = matrix.values.slice(start, end)
            .map((values, index) => [

                matrix.rows[start + index],

                ...values.map(value =>
                    type === "tfidf"
                        ? Number(value).toFixed(4)
                        : value
                )
            ]);

        renderTable(
            $(`${type}-table`),
            ["Dokumen", ...matrix.columns],
            rows,
            true
        );

        renderPagination(
            $(`${type}-pagination`),
            page,
            totalPages,
            nextPage => renderMatrix(type, nextPage)
        );
    }


    // =====================================
    // LOAD ANALYSIS RESULTS
    // =====================================

    async function loadResults(result) {

    analysisData = result.analysis;

    if (!analysisData) {

        throw new Error("Hasil analisis tidak tersedia.");
    }

    renderStatistics(analysisData);

    renderVisualizations(analysisData);

    renderMatrix("bow");

    renderMatrix("tfidf");

    $("export-button").disabled = false;

    $("export-filtered-button").disabled = false;

    if (
        ["comments", "preprocessing", "dataset"]
            .includes(currentPage)
    ) {

        await loadComments(currentPage, 1);
    }
}


    // =====================================
    // ANALYZE YOUTUBE
    // =====================================

    $("analysis-form").addEventListener("submit", async event => {

        event.preventDefault();

        if (busy) return;

        clearNotification();

        const videoUrl = $("video-url").value.trim();

        const maxComments = Number(
            $("max-comments").value
        );

        if (!videoUrl) {

            notify("Masukkan link video YouTube.", "error");

            return;
        }

        if (
            !Number.isInteger(maxComments) ||
            maxComments < 1 ||
            maxComments > 1000
        ) {

            notify(
                "Jumlah komentar harus antara 1 dan 1000.",
                "error"
            );

            return;
        }

        setBusy(
            true,
            "Mengambil komentar, preprocessing, dan membuat visualisasi."
        );

        try {

            const result = await apiRequest("/api/analyze", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    video_url: videoUrl,
                    max_comments: maxComments
                })
            });

            await loadResults(result);

            notify("Analisis komentar berhasil diselesaikan.");

        } catch (error) {

            notify(error.message, "error");

        } finally {

            setBusy(false);
        }
    });


    // =====================================
    // COMMENTS AND PREPROCESSING
    // =====================================

    async function loadComments(type, page = 1) {

    const container = $(`${type}-table`);

    if (!analysisData) {

        renderEmpty(
            container,
            "Jalankan analisis komentar terlebih dahulu."
        );

        $(`${type}-pagination`).replaceChildren();

        return;
    }

    let comments = [...analysisData.comments];

    if (type === "dataset") {

        const keyword = activeFilters.keyword.toLowerCase();

        comments = comments.filter(comment => {

            const text = String(
                comment[activeFilters.search_column] ?? ""
            ).toLowerCase();

            return (
                text.includes(keyword)
                && Number(comment.likes || 0)
                    >= activeFilters.min_likes
            );
        });

        if (activeFilters.sort_by === "Likes Terbanyak") {

            comments.sort(
                (a, b) => Number(b.likes) - Number(a.likes)
            );

        } else if (
            activeFilters.sort_by === "Likes Tersedikit"
        ) {

            comments.sort(
                (a, b) => Number(a.likes) - Number(b.likes)
            );

        } else if (activeFilters.sort_by === "Terlama") {

            comments.sort(
                (a, b) => String(a.published_at)
                    .localeCompare(String(b.published_at))
            );

        } else {

            comments.sort(
                (a, b) => String(b.published_at)
                    .localeCompare(String(a.published_at))
            );
        }

        $("filter-count").textContent =
            `${comments.length} komentar ditemukan`;
    }

    const perPage = 20;

    const totalPages = Math.max(
        1,
        Math.ceil(comments.length / perPage)
    );

    page = Math.max(1, Math.min(page, totalPages));

    const paginated = comments.slice(
        (page - 1) * perPage,
        page * perPage
    );

    let headers;
    let rows;

    if (type === "preprocessing") {

        headers = [
            "Komentar Asli",
            "Case Folding",
            "Noise Removal",
            "Tokenization",
            "Normalization",
            "Stopword Removal",
            "Stemming",
            "Hasil Akhir"
        ];

        rows = paginated.map(comment => [

            comment.original,

            comment.case_folding,

            comment.noise_removal,

            comment.tokenization,

            comment.normalization,

            comment.stopword_removal,

            comment.stemming,

            comment.final_text
        ]);

    } else if (type === "dataset") {

        headers = [
            "Komentar Asli",
            "Hasil Preprocessing",
            "Likes",
            "Waktu Publikasi"
        ];

        rows = paginated.map(comment => [

            comment.original,

            comment.final_text,

            comment.likes,

            comment.published_at
        ]);

    } else {

        headers = [
            "Komentar",
            "Likes",
            "Waktu Publikasi"
        ];

        rows = paginated.map(comment => [

            comment.original,

            comment.likes,

            comment.published_at
        ]);
    }

    renderTable(container, headers, rows);

    renderPagination(
        $(`${type}-pagination`),
        page,
        totalPages,
        nextPage => loadComments(type, nextPage)
    );
}


    // =====================================
    // FILTER DATASET
    // =====================================

    $("filter-form").addEventListener("submit", event => {

        event.preventDefault();

        activeFilters = {

            keyword: $("filter-keyword").value.trim(),

            search_column: $("filter-column").value,

            min_likes: Math.max(
                0,
                Number($("filter-likes").value) || 0
            ),

            sort_by: $("filter-sort").value
        };

        loadComments("dataset", 1);
    });


    // =====================================
    // DOWNLOAD WORD CLOUD
    // =====================================

    $("download-wordcloud").addEventListener("click", () => {

        if (!analysisData?.wordcloud) return;

        const link = document.createElement("a");

        link.href =
            `data:image/png;base64,${analysisData.wordcloud}`;

        link.download = "COMA_wordcloud.png";

        link.click();
    });


    // =====================================
    // EXPORT CSV
    // =====================================

    

async function downloadCSV(filtered = false) {

    if (!analysisData || busy) {

        notify("Belum ada dataset untuk diunduh.", "error");

        return;
    }

    let comments = [...analysisData.comments];

    if (filtered) {

        const keyword = activeFilters.keyword.toLowerCase();

        comments = comments.filter(comment => {

            const text = String(
                comment[activeFilters.search_column] ?? ""
            ).toLowerCase();

            return (
                text.includes(keyword)
                && Number(comment.likes || 0)
                    >= activeFilters.min_likes
            );
        });

        if (activeFilters.sort_by === "Likes Terbanyak") {

            comments.sort(
                (a, b) => Number(b.likes) - Number(a.likes)
            );

        } else if (
            activeFilters.sort_by === "Likes Tersedikit"
        ) {

            comments.sort(
                (a, b) => Number(a.likes) - Number(b.likes)
            );

        } else if (activeFilters.sort_by === "Terlama") {

            comments.sort(
                (a, b) => String(a.published_at)
                    .localeCompare(String(b.published_at))
            );

        } else {

            comments.sort(
                (a, b) => String(b.published_at)
                    .localeCompare(String(a.published_at))
            );
        }
    }

    if (!comments.length) {

        notify("Tidak ada komentar untuk diunduh.", "error");

        return;
    }

    try {

        const response = await fetch("/api/export", {

            method: "POST",

            credentials: "same-origin",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                comments: comments,
                filtered: filtered
            })
        });

        if (response.status === 401) {

            window.location.assign("/");

            return;
        }

        if (!response.ok) {

            const result = await response.json();

            throw new Error(result.message || "Export gagal.");
        }

        const blob = await response.blob();

        const url = URL.createObjectURL(blob);

        const link = document.createElement("a");

        link.href = url;

        link.download = filtered
            ? "COMA_filtered_comments.csv"
            : "COMA_comments.csv";

        link.click();

        setTimeout(() => URL.revokeObjectURL(url), 1000);

    } catch (error) {

        notify(error.message, "error");
    }
}


$("export-button").addEventListener("click", () => {

    downloadCSV(false);
});


$("export-filtered-button").addEventListener("click", () => {

    downloadCSV(true);
});


$("import-button").addEventListener("click", () => {

        if (!busy) {

            $("csv-file").click();
        }
    });


    $("csv-file").addEventListener("change", async event => {

        const file = event.target.files[0];

        if (!file || busy) return;

        if (!file.name.toLowerCase().endsWith(".csv")) {

            notify("Pilih file dengan format CSV.", "error");

            event.target.value = "";

            return;
        }

        if (file.size > 4 * 1024 * 1024) {

            notify("Ukuran file melebihi 4 MB.", "error");

            event.target.value = "";

            return;
        }

        const formData = new FormData();

        formData.append("file", file);

        clearNotification();

        setBusy(true, "Membaca dan memproses dataset CSV.");

        try {

            const result = await apiRequest("/api/import", {
                method: "POST",
                body: formData
            });

            await loadResults(result);

            openPage("overview");

            notify("Dataset CSV berhasil diimpor.");

        } catch (error) {

            notify(error.message, "error");

        } finally {

            setBusy(false);

            event.target.value = "";
        }
    });


    // =====================================
    // DISCONNECT API
    // =====================================

    async function disconnectAPI() {

        if (busy) {

            notify(
                "Tunggu sampai proses analisis selesai.",
                "error"
            );

            return;
        }

        const confirmed = window.confirm(
            "Putuskan koneksi API? Dataset sesi ini akan dihapus."
        );

        if (!confirmed) return;

        try {

            await apiRequest("/api/disconnect", {
                method: "POST"
            });

            analysisData = null;

            window.location.assign("/");

        } catch (error) {

            notify(error.message, "error");
        }
    }


    $("disconnect-button")
        .addEventListener("click", disconnectAPI);

    $("settings-disconnect")
        .addEventListener("click", disconnectAPI);


    // =====================================
    // INITIALIZATION
    // =====================================

    async function initializeDashboard() {

        $("export-button").disabled = true;

        [
            "comments-table",
            "preprocessing-table",
            "frequency-table",
            "bow-table",
            "tfidf-table",
            "top-tfidf-table",
            "dataset-table"
        ].forEach(id => {

            renderEmpty(
                $(id),
                "Belum ada hasil analisis."
            );
        });

        try {

            const status = await apiRequest("/api/status");

            if (!status.connected) {

                window.location.assign("/");

                return;
            }

            $("settings-status").textContent = "Connected";

            

        } catch (error) {

            notify(error.message, "error");
        }

        refreshIcons();
    }

    initializeDashboard();

}