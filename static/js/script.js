
/* =====================================
   IRA FUTUREMIND AI
   WEBSITE INTERACTIONS
===================================== */


/* NAVIGATION */

const menuToggle = document.getElementById("menuToggle");
const navLinks = document.getElementById("navLinks");

if (menuToggle && navLinks) {

    menuToggle.addEventListener("click", () => {
        navLinks.classList.toggle("show");
    });

    navLinks.querySelectorAll("a").forEach(link => {

        link.addEventListener("click", () => {
            navLinks.classList.remove("show");
        });

    });
}


/* 3D MOUSE MOVEMENT */

const heroVisual = document.getElementById("heroVisual");

const canUseMouse = window.matchMedia(
    "(pointer: fine) and (prefers-reduced-motion: no-preference)"
).matches;

if (heroVisual && canUseMouse) {

    const tiltCards = heroVisual.querySelectorAll(".tilt-card");

    heroVisual.addEventListener("mousemove", (event) => {

        const rect = heroVisual.getBoundingClientRect();

        const x = (event.clientX - rect.left) / rect.width;
        const y = (event.clientY - rect.top) / rect.height;

        const rotateY = (x - 0.5) * 14;
        const rotateX = (0.5 - y) * 10;

        tiltCards.forEach((card, index) => {

            const depth = index === 0 ? 1 : -0.7;

            card.style.transform = `
                rotateX(${rotateX * depth}deg)
                rotateY(${rotateY * depth}deg)
                translateZ(${index === 0 ? 25 : 40}px)
            `;

        });

    });


    heroVisual.addEventListener("mouseleave", () => {

        tiltCards.forEach((card, index) => {

            card.style.transform = index === 0
                ? "rotateX(0deg) rotateY(0deg) translateZ(0px)"
                : "rotateY(0deg) rotateX(0deg) translateZ(0px)";

        });

    });

}


/* ACTIVITY CARD 3D EFFECT */

if (canUseMouse) {

    document.querySelectorAll(".activity-card").forEach(card => {

        card.addEventListener("mousemove", (event) => {

            const rect = card.getBoundingClientRect();

            const x = (event.clientX - rect.left) / rect.width;
            const y = (event.clientY - rect.top) / rect.height;

            const rotateY = (x - 0.5) * 7;
            const rotateX = (0.5 - y) * 7;

            card.style.transform = `
                perspective(900px)
                rotateX(${rotateX}deg)
                rotateY(${rotateY}deg)
                translateY(-5px)
            `;

        });

        card.addEventListener("mouseleave", () => {
            card.style.transform = "";
        });

    });

}


/* SCROLL REVEAL ANIMATION */

const revealElements = document.querySelectorAll(
    ".pillar-card, .activity-card, .future-card, " +
    ".growth-card, .parent-feature"
);

if ("IntersectionObserver" in window) {

    const observer = new IntersectionObserver((entries) => {

        entries.forEach(entry => {

            if (entry.isIntersecting) {

                entry.target.classList.add("visible");

                observer.unobserve(entry.target);

            }

        });

    }, {
        threshold: 0.12
    });

    revealElements.forEach(element => {

        element.classList.add("reveal");

        observer.observe(element);

    });

} else {

    revealElements.forEach(element => {
        element.classList.add("visible");
    });

}


/* CHAT WINDOW */

const chatWindow = document.getElementById("chatWindow");
const chatInput = document.getElementById("chatInput");
const chatMessages = document.getElementById("chatMessages");
const chatForm = document.getElementById("chatForm");


function toggleChat() {

    if (!chatWindow) return;

    chatWindow.classList.toggle("open");

    if (chatWindow.classList.contains("open")) {
        setTimeout(() => chatInput.focus(), 100);
    }

}


function openChat() {

    if (!chatWindow) return;

    chatWindow.classList.add("open");

    setTimeout(() => chatInput.focus(), 100);

}


function addMessage(message, type) {

    const messageElement = document.createElement("div");

    messageElement.className =
        type === "user" ? "user-message" : "bot-message";

    // textContent prevents HTML from being interpreted as markup.
    messageElement.textContent = message;

    chatMessages.appendChild(messageElement);

    chatMessages.scrollTop = chatMessages.scrollHeight;

}


function showTyping() {

    const typing = document.createElement("div");

    typing.className = "bot-message typing-message";
    typing.textContent = "IRA AI is thinking...";

    typing.id = "typingIndicator";

    chatMessages.appendChild(typing);

    chatMessages.scrollTop = chatMessages.scrollHeight;

}


function removeTyping() {

    const typing = document.getElementById("typingIndicator");

    if (typing) {
        typing.remove();
    }

}


/* SEND QUESTION TO FLASK */

async function sendMessage(message) {

    message = message.trim();

    if (!message) return;

    addMessage(message, "user");

    chatInput.disabled = true;

    const sendButton = chatForm.querySelector("button");

    sendButton.disabled = true;

    showTyping();

    try {

        const response = await fetch("/api/assistant", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })

        });


        const data = await response.json();

        removeTyping();

        if (!response.ok) {
            throw new Error(data.reply || "Assistant request failed.");
        }

        addMessage(
            data.reply || "I couldn't find an answer.",
            "bot"
        );


    } catch (error) {

        removeTyping();

        addMessage(
            "Sorry! I couldn't connect to IRA AI. Please try again.",
            "bot"
        );

        console.error("IRA AI error:", error);

    } finally {

        chatInput.disabled = false;

        sendButton.disabled = false;

        chatInput.focus();

    }

}


/* CHAT FORM */

if (chatForm) {

    chatForm.addEventListener("submit", (event) => {

        event.preventDefault();

        const message = chatInput.value.trim();

        if (!message) return;

        chatInput.value = "";

        sendMessage(message);

    });

}


/* QUICK QUESTIONS */

function quickAsk(question) {

    openChat();

    sendMessage(question);

}


/* ADMISSION ENQUIRY */

const enquiryForm = document.getElementById("enquiryForm");

if (enquiryForm) {

    enquiryForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        const status = document.getElementById("enquiryStatus");

        const submitButton = enquiryForm.querySelector(
            'button[type="submit"]'
        );

        const formData = new FormData(enquiryForm);

        const payload = Object.fromEntries(formData.entries());

        status.textContent = "Submitting your enquiry...";

        submitButton.disabled = true;

        try {

            const response = await fetch("/api/enquiry", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(payload)

            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.message || "Unable to submit enquiry."
                );
            }

            status.textContent = data.message;

            enquiryForm.reset();

        } catch (error) {

            status.textContent =
                error.message || "Something went wrong. Please try again.";

            console.error("Enquiry error:", error);

        } finally {

            submitButton.disabled = false;

        }

    });

}


/* CLOSE CHAT WHEN ESCAPE IS PRESSED */

document.addEventListener("keydown", (event) => {

    if (event.key === "Escape" && chatWindow) {
        chatWindow.classList.remove("open");
    }

});
