document.addEventListener('DOMContentLoaded', () => {
    const imageList = document.getElementById('imageList');
    const mainImage = document.getElementById('mainImage');
    const placeholderText = document.getElementById('placeholderText');
    const presetList = document.getElementById('presetList');
    const shutterBtn = document.getElementById('shutterBtn');
    const aiOverlay = document.getElementById('aiOverlay');
    const aiStatusText = document.getElementById('aiStatusText');
    const progressBar = document.getElementById('progressBar');
    const aiResult = document.getElementById('aiResult');
    
    let currentImageBlob = null;
    let currentPreset = "默认风格，给出通用的构图建议"; // Default preset
    let isProcessing = false;
    let progressInterval = null;

    // 1. Fetch and Render Image List
    fetch('/api/images')
        .then(response => response.json())
        .then(images => {
            imageList.innerHTML = '';
            if (images.length === 0) {
                imageList.innerHTML = '<div class="loading-text">无图片</div>';
                return;
            }
            
            images.forEach(img => {
                const div = document.createElement('div');
                div.className = 'image-item';
                div.innerHTML = `<img src="${img.url}" alt="${img.name}" loading="lazy">`;
                div.addEventListener('click', () => selectImage(img.url, div));
                imageList.appendChild(div);
            });
        })
        .catch(err => {
            console.error('Error loading images:', err);
            imageList.innerHTML = '<div class="loading-text">加载失败</div>';
        });

    // 2. Image Selection
    async function selectImage(url, element) {
        // Highlight active item
        document.querySelectorAll('.image-item').forEach(el => el.classList.remove('active'));
        element.classList.add('active');
        
        // Update main view
        mainImage.src = url;
        mainImage.style.display = 'block';
        placeholderText.style.display = 'none';
        
        // Hide previous AI result if any
        aiOverlay.style.display = 'none';
        aiOverlay.classList.remove('slide-up');
        aiResult.innerHTML = '';
        aiResult.style.display = 'none';
        aiResult.style.maxHeight = '50vh'; // Reset height
        
        // Clear countdown interval if exists
        if (window.currentCountdownInterval) {
            clearInterval(window.currentCountdownInterval);
            window.currentCountdownInterval = null;
        }
        
        // Enable shutter button
        shutterBtn.disabled = true; // Disable until blob is loaded
        
        try {
            // Fetch image as blob for uploading later
            const response = await fetch(url);
            currentImageBlob = await response.blob();
            shutterBtn.disabled = false;
        } catch (err) {
            console.error('Error fetching image blob:', err);
            alert('图片加载失败，请重试');
        }
    }

    // 3. Preset Selection
    presetList.addEventListener('click', (e) => {
        const item = e.target.closest('.preset-item');
        if (!item) return;
        
        document.querySelectorAll('.preset-item').forEach(el => el.classList.remove('active'));
        item.classList.add('active');
        currentPreset = item.dataset.preset;
        
        // Hide previous AI result if any when preset changes
        if (aiOverlay.style.display === 'block') {
            aiOverlay.style.display = 'none';
            aiOverlay.classList.remove('slide-up');
            aiResult.innerHTML = '';
            aiResult.style.display = 'none';
            aiResult.style.maxHeight = '50vh'; // Reset height
            
            if (window.currentCountdownInterval) {
                clearInterval(window.currentCountdownInterval);
                window.currentCountdownInterval = null;
            }
        }
    });

    // 4. Shutter Action (AI Process)
    shutterBtn.addEventListener('click', async () => {
        if (!currentImageBlob || isProcessing) return;
        
        startAIProcess();
        
        const formData = new FormData();
        formData.append('image', currentImageBlob, 'image.jpg');
        formData.append('preset', currentPreset);

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) throw new Error('Network response was not ok');
            if (!response.body) throw new Error('ReadableStream not supported');

            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            let firstChunkReceived = false;

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;
                
                const chunk = decoder.decode(value, { stream: true });
                
                if (!firstChunkReceived) {
                    firstChunkReceived = true;
                    completeProgressBar();
                }
                
                // Use a dedicated content container to avoid interfering with countdown
                let contentContainer = aiResult.querySelector('.ai-content-body');
                if (!contentContainer) {
                    contentContainer = document.createElement('div');
                    contentContainer.className = 'ai-content-body';
                    aiResult.prepend(contentContainer);
                }
                contentContainer.innerHTML += chunk;
                
                // Auto scroll to bottom
                aiResult.scrollTop = aiResult.scrollHeight;
            }
            
            // Start countdown to slide up AFTER complete response is received
            let countdownValue = 3;
            const countdownEl = document.createElement('div');
            countdownEl.className = 'countdown-text';
            countdownEl.style.cssText = 'text-align: right; font-size: 13px; color: rgba(255,255,255,0.6); margin-top: 15px; font-style: italic; border-top: 1px dashed rgba(255,255,255,0.2); padding-top: 8px;';
            countdownEl.textContent = `将在 ${countdownValue}s 后收起...`;
            aiResult.appendChild(countdownEl);
            aiResult.scrollTop = aiResult.scrollHeight;

            window.currentCountdownInterval = setInterval(() => {
                countdownValue--;
                if (countdownValue > 0) {
                    countdownEl.textContent = `将在 ${countdownValue}s 后收起...`;
                } else {
                    clearInterval(window.currentCountdownInterval);
                    countdownEl.style.display = 'none';
                    aiOverlay.classList.add('slide-up');
                    aiResult.scrollTop = 0; // Reset scroll when sliding up
                }
            }, 1000);

            // Add click listener to hide overlay completely if needed
            aiOverlay.onclick = () => {
                aiOverlay.style.display = 'none';
                aiOverlay.classList.remove('slide-up');
                if (window.currentCountdownInterval) {
                    clearInterval(window.currentCountdownInterval);
                    window.currentCountdownInterval = null;
                }
            };
            
        } catch (err) {
            console.error('AI Error:', err);
            aiResult.innerHTML = `<div style="color: #ff4d4d;">发生错误: ${err.message}</div>`;
            completeProgressBar(); // Stop progress bar anyway
        } finally {
            isProcessing = false;
            shutterBtn.disabled = false;
        }
    });

    function startAIProcess() {
        isProcessing = true;
        shutterBtn.disabled = true;
        
        // Stop any existing countdown
        if (window.currentCountdownInterval) {
            clearInterval(window.currentCountdownInterval);
            window.currentCountdownInterval = null;
        }
        
        // Reset UI
        aiOverlay.classList.remove('slide-up');
        aiOverlay.style.display = 'block';
        aiStatusText.style.display = 'block';
        aiStatusText.textContent = 'AI处理中...';
        progressBar.style.width = '0%';
        progressBar.parentElement.style.display = 'block';
        aiResult.style.display = 'none';
        aiResult.innerHTML = '';
        aiResult.style.maxHeight = '50vh'; // Reset height to default
        
        // Start fake progress bar (3-5s duration)
        // Let's aim for 4s (4000ms) to reach 90%, then wait for first chunk
        let progress = 0;
        const intervalTime = 50; // Update every 50ms
        const totalSteps = 4000 / intervalTime; // 80 steps
        const stepSize = 90 / totalSteps; // Increment per step
        
        if (progressInterval) clearInterval(progressInterval);
        
        progressInterval = setInterval(() => {
            progress += stepSize;
            if (progress >= 90) {
                progress = 90;
                // Don't clear interval, just hold at 90% until response comes
            }
            progressBar.style.width = `${progress}%`;
        }, intervalTime);
    }

    function completeProgressBar() {
        if (progressInterval) clearInterval(progressInterval);
        progressBar.style.width = '100%';
        
        // Small delay to show 100% then switch to result
        setTimeout(() => {
            aiStatusText.style.display = 'none';
            progressBar.parentElement.style.display = 'none';
            aiResult.style.display = 'block';
        }, 300);
    }
});
