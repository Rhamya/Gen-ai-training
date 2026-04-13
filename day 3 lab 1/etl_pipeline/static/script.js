document.addEventListener("DOMContentLoaded", () => {
    const uploadZone = document.getElementById('uploadZone');
    const fileInput = document.getElementById('fileInput');
    const statusTracker = document.getElementById('statusTracker');
    const actionSection = document.getElementById('actionSection');
    const errorBox = document.getElementById('errorBox');
    const downloadBtn = document.getElementById('downloadBtn');
    const resetBtn = document.getElementById('resetBtn');

    // UI Steps
    const stepExtract = document.getElementById('step-extract');
    const stepTransform = document.getElementById('step-transform');
    const stepLoad = document.getElementById('step-load');
    const conn1 = document.getElementById('conn1');
    const conn2 = document.getElementById('conn2');

    // Drag and Drop Effects
    uploadZone.addEventListener('click', () => fileInput.click());

    uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadZone.classList.add('dragover');
    });

    uploadZone.addEventListener('dragleave', () => {
        uploadZone.classList.remove('dragover');
    });

    uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadZone.classList.remove('dragover');
        if (e.dataTransfer.files.length) {
            fileInput.files = e.dataTransfer.files;
            handleFileUpload(fileInput.files[0]);
        }
    });

    fileInput.addEventListener('change', () => {
        if (fileInput.files.length) {
            handleFileUpload(fileInput.files[0]);
        }
    });

    resetBtn.addEventListener('click', resetUI);

    async function handleFileUpload(file) {
        if (!file.name.endsWith('.csv')) {
            showError("Please upload a valid .csv file.");
            return;
        }

        // Reset UI
        errorBox.classList.add('hidden');
        uploadZone.classList.add('hidden');
        statusTracker.classList.remove('hidden');
        
        // Start Step 1
        setStep(stepExtract, 'active');

        const formData = new FormData();
        formData.append('file', file);

        try {
            // Upload
            const uploadRes = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            if (!uploadRes.ok) throw new Error("Upload failed.");
            const uploadData = await uploadRes.json();

            // Move to Step 2
            setStep(stepExtract, 'completed');
            conn1.classList.add('completed');
            setStep(stepTransform, 'active');

            // Simulate slight delay for effect
            await new Promise(r => setTimeout(r, 800));

            // Process Data
            const processRes = await fetch('/api/process', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(uploadData)
            });

            const processData = await processRes.json();

            if (!processRes.ok || processData.status === 'failed') {
                throw new Error(processData.errors ? processData.errors.join(", ") : "Processing failed.");
            }

            // Move to Step 3
            setStep(stepTransform, 'completed');
            conn2.classList.add('completed');
            setStep(stepLoad, 'active');

            // Simulate slight delay
            await new Promise(r => setTimeout(r, 600));
            setStep(stepLoad, 'completed');

            // Show download button
            downloadBtn.href = processData.download_url;
            actionSection.classList.remove('hidden');

        } catch (err) {
            showError("Error: " + err.message);
            resetUI(true);
        }
    }

    function setStep(element, state) {
        element.classList.remove('pending', 'active', 'completed');
        element.classList.add(state);
    }

    function showError(msg) {
        errorBox.textContent = msg;
        errorBox.classList.remove('hidden');
    }

    function resetUI(keepError = false) {
        fileInput.value = '';
        uploadZone.classList.remove('hidden');
        if (!keepError) {
            statusTracker.classList.add('hidden');
            errorBox.classList.add('hidden');
        }
        actionSection.classList.add('hidden');

        // Reset Steps
        const steps = [stepExtract, stepTransform, stepLoad];
        const conns = [conn1, conn2];
        
        steps.forEach(s => setStep(s, 'pending'));
        conns.forEach(c => c.classList.remove('completed'));
    }
});
