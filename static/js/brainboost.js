
/* =========================================================
   IRA FUTUREMIND AI — BRAINBOOST ZONE
   Features:
   1. Brain Games
   2. Student vs Stockfish Chess AI
   3. Online Assessments
   4. Verbal & Spoken English Practice
   5. Student Progress Reports
   6. Teacher Feedback
========================================================= */

const BB_API = "/api/brainboost";

let bbStudentId = null;
let bbStudentName = "";
let bbStudentGroup = "Both";
let bbCurrentQuestions = [];
let bbSpeechRecognition = null;

/* =========================================================
   COMMON HELPERS
========================================================= */

const bb = (id) => document.getElementById(id);

async function bbRequest(url, options = {}) {
    const response = await fetch(url, {
        headers: {
            "Content-Type": "application/json"
        },
        ...options
    });

    let data;

    try {
        data = await response.json();
    } catch {
        throw new Error("Server returned an invalid response.");
    }

    if (!response.ok || data.success === false) {
        throw new Error(
            data.message ||
            data.error ||
            "Request failed."
        );
    }

    return data;
}

function bbEscape(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

function bbSetStatus(message, error = false) {
    const element = bb("bbStudentStatus");

    if (!element) return;

    element.textContent = message;
    element.style.color = error ? "#dc2626" : "#64748b";
}

function bbNotice(message) {
    return `
        <div class="bb-notice">
            ${bbEscape(message)}
        </div>
    `;
}

/* =========================================================
   STUDENT REGISTRATION
========================================================= */

async function bbStart() {
    const name = bb("bbStudentName")?.value.trim();
    const group = bb("bbStudentGroup")?.value || "Both";

    if (!name) {
        bbSetStatus("Please enter the student name.", true);
        return;
    }

    const button = bb("bbStartButton");

    if (button) {
        button.disabled = true;
    }

    try {
        const data = await bbRequest(`${BB_API}/student`, {
            method: "POST",
            body: JSON.stringify({
                name,
                display_name: name,
                class_group: group
            })
        });

        bbStudentId =
            data.student_id ||
            data.id ||
            data.student?.id;

        bbStudentName = name;
        bbStudentGroup = group;

        if (!bbStudentId) {
            throw new Error(
                "Student ID was not returned by the server."
            );
        }

        bbSetStatus(
            `Welcome ${name}! Your learning space is ready.`
        );

        bbShowWorkspace("Welcome to BrainBoost", `
            <div class="bb-result bb-success">
                <h3>Hello ${bbEscape(name)}! 🎉</h3>
                <p>Your BrainBoost learning profile is ready.</p>
                <p>Choose any activity card to begin learning.</p>
            </div>
        `);

    } catch (error) {
        bbSetStatus(error.message, true);

    } finally {
        if (button) {
            button.disabled = false;
        }
    }
}

/* =========================================================
   WORKSPACE MANAGEMENT
========================================================= */

function bbShowWorkspace(title, content) {
    const workspace = bb("bbWorkspace");

    if (!workspace) return;

    workspace.hidden = false;

    const titleElement = bb("bbWorkspaceTitle");
    const contentElement = bb("bbWorkspaceContent");

    if (titleElement) {
        titleElement.textContent = title;
    }

    if (contentElement) {
        contentElement.innerHTML = content;
    }

    workspace.classList.add("active");

    workspace.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}

function bbClose() {
    bbStopSpeaking();

    const workspace = bb("bbWorkspace");

    if (!workspace) return;

    workspace.classList.remove("active");
    workspace.hidden = true;
}

function bbRequireStudent() {
    if (!bbStudentId) {
        bbSetStatus(
            "Please register your student profile first.",
            true
        );

        bb("bbStudentName")?.focus();

        return false;
    }

    return true;
}

/* =========================================================
   ACTIVITY NAVIGATION
========================================================= */

async function bbOpenActivity(action) {
    if (!bbRequireStudent()) return;

    const activities = {
        games: bbOpenGames,
        chess: bbOpenChess,
        speaking: bbOpenSpeaking,
        tests: bbOpenTests,
        progress: bbOpenProgress,
        feedback: bbOpenFeedback
    };

    if (activities[action]) {
        await activities[action]();
    }
}

/* =========================================================
   1. BRAIN GAMES
========================================================= */

function bbOpenGames() {
    bbShowWorkspace("🧠 Brain Games", `
        <p>Choose a brain game and challenge yourself!</p>

        <div class="brainboost-grid">

            <div class="brainboost-card"
                 onclick="bbStartMathGame()">

                <div class="bb-icon">🔢</div>
                <h3>Math Challenge</h3>
                <p>Improve calculation speed.</p>

            </div>

            <div class="brainboost-card"
                 onclick="bbStartMemoryGame()">

                <div class="bb-icon">🧩</div>
                <h3>Memory Challenge</h3>
                <p>Test your memory skills.</p>

            </div>

            <div class="brainboost-card"
                 onclick="bbStartWordGame()">

                <div class="bb-icon">🔤</div>
                <h3>Word Challenge</h3>
                <p>Build vocabulary.</p>

            </div>

        </div>

        <div id="bbGameArea"></div>
    `);
}

/* ---------------- MATH CHALLENGE ---------------- */

function bbStartMathGame() {
    const a = Math.floor(Math.random() * 20) + 1;
    const b = Math.floor(Math.random() * 20) + 1;
    const answer = a + b;

    bb("bbGameArea").innerHTML = `
        <div class="bb-question">

            <h3>Math Challenge</h3>

            <h2>${a} + ${b} = ?</h2>

            <input
                class="bb-input"
                id="bbGameAnswer"
                type="number"
                placeholder="Enter your answer"
            >

            <button
                class="brainboost-btn"
                onclick="bbCheckMath(${answer})">
                Check Answer
            </button>

            <p id="bbGameResult"></p>

            <button
                class="brainboost-btn"
                onclick="bbStartMathGame()">
                New Question
            </button>

        </div>
    `;
}

function bbCheckMath(answer) {
    const input = bb("bbGameAnswer");
    const result = bb("bbGameResult");

    if (!input || !result) return;

    if (!input.value.trim()) {
        result.textContent = "Enter your answer first.";
        return;
    }

    const entered = Number(input.value);

    if (entered === answer) {
        result.textContent = "🎉 Correct answer! Excellent work!";
        result.style.color = "green";
    } else {
        result.textContent = "Not quite! Try again.";
        result.style.color = "red";
    }
}

/* ---------------- MEMORY CHALLENGE ---------------- */

function bbStartMemoryGame() {
    const numbers = Array.from(
        { length: 5 },
        () => Math.floor(Math.random() * 9) + 1
    );

    const area = bb("bbGameArea");

    if (!area) return;

    area.innerHTML = `
        <div class="bb-question">

            <h3>Memory Challenge</h3>

            <h2 id="bbMemoryNumbers">
                ${numbers.join(" - ")}
            </h2>

            <p>Remember these numbers, then click Hide.</p>

            <button
                class="brainboost-btn"
                id="bbMemoryHide">
                Hide Numbers
            </button>

            <div id="bbMemoryInput"></div>

        </div>
    `;

    bb("bbMemoryHide").onclick = () => {
        bb("bbMemoryNumbers").textContent = "?????";

        bb("bbMemoryInput").innerHTML = `
            <p>Enter the five numbers in the correct order:</p>

            <input
                class="bb-input"
                id="bbMemoryAnswer"
                type="text"
                inputmode="numeric"
                placeholder="Example: 12345"
            >

            <button
                class="brainboost-btn"
                onclick="bbCheckMemory('${numbers.join("")}')">
                Submit
            </button>

            <p id="bbMemoryResult"></p>
        `;
    };
}

function bbCheckMemory(answer) {
    const input = bb("bbMemoryAnswer");
    const result = bb("bbMemoryResult");

    if (!input || !result) return;

    const entered = input.value.replace(/\D/g, "");

    if (!entered) {
        result.textContent = "Please enter the numbers.";
        return;
    }

    result.textContent = entered === answer
        ? "🎉 Perfect memory!"
        : "Good try! Practise again.";
}

/* ---------------- WORD CHALLENGE ---------------- */

function bbStartWordGame() {
    const words = [
        {
            word: "HAPPY",
            hint: "A feeling of joy"
        },
        {
            word: "PLANET",
            hint: "Earth is one of these"
        },
        {
            word: "SCHOOL",
            hint: "A place to learn"
        },
        {
            word: "GARDEN",
            hint: "A place where plants grow"
        },
        {
            word: "COURAGE",
            hint: "The ability to face fear"
        },
        {
            word: "SCIENCE",
            hint: "The study of the natural world"
        }
    ];

    const item = words[
        Math.floor(Math.random() * words.length)
    ];

    bb("bbGameArea").innerHTML = `
        <div class="bb-question">

            <h3>Word Challenge</h3>

            <p>Hint: ${bbEscape(item.hint)}</p>

            <input
                class="bb-input"
                id="bbWordAnswer"
                placeholder="Enter the word"
            >

            <button
                class="brainboost-btn"
                onclick="bbCheckWord('${item.word}')">
                Check Answer
            </button>

            <p id="bbWordResult"></p>

            <button
                class="brainboost-btn"
                onclick="bbStartWordGame()">
                New Word
            </button>

        </div>
    `;
}

function bbCheckWord(answer) {
    const input = bb("bbWordAnswer");
    const result = bb("bbWordResult");

    if (!input || !result) return;

    const entered = input.value.trim().toUpperCase();

    if (!entered) {
        result.textContent = "Enter a word first.";
        return;
    }

    result.textContent = entered === answer
        ? "🎉 Correct! Excellent vocabulary!"
        : "Try again!";
}

/* =========================================================
   2. CHESS AI — STUDENT VS STOCKFISH
   Compatible with chess.js 0.10.3
========================================================= */

let bbChessGame = null;
let bbChessWorker = null;
let bbChessSelected = null;
let bbChessThinking = false;
let bbChessGameOver = false;
let bbChessEngineReady = false;
let bbChessEnginePending = false;
let bbChessDifficulty = "medium";
let bbChessIgnoreNextBestMove = false;

const bbChessEnginePath =
    "/static/engine/stockfish-19-lite-single.js";

/* ---------------- OPEN CHESS ---------------- */

function bbOpenChess() {
    if (typeof Chess === "undefined") {
        bbShowWorkspace("♟️ Chess AI", `
            <div class="bb-result bb-error">
                <h3>Chess library not loaded</h3>
                <p>Please check that chess.min.js is included before brainboost.js.</p>
            </div>
        `);

        return;
    }

    bbChessGame = new Chess();

    bbChessSelected = null;
    bbChessThinking = false;
    bbChessGameOver = false;
    bbChessEnginePending = false;
    bbChessIgnoreNextBestMove = false;

    bbShowWorkspace("♟️ Chess AI — Student vs Computer", `

        <div class="bb-chess-panel">

            <div class="bb-chess-toolbar">

                <label for="bbChessDifficulty">
                    AI Difficulty
                </label>

                <select
                    id="bbChessDifficulty"
                    class="bb-select"
                    onchange="bbSetChessDifficulty(this.value)">

                    <option value="easy">Easy</option>
                    <option value="medium" selected>Medium</option>
                    <option value="hard">Hard</option>

                </select>

            </div>

            <div class="bb-chess-status" id="bbChessStatus">
                You play White. Computer plays Black.
            </div>

            <div
                class="bb-chess-board"
                id="bbChessBoard">
            </div>

            <div class="bb-chess-controls">

                <button
                    class="brainboost-btn"
                    onclick="bbChessUndo()">
                    ↶ Undo
                </button>

                <button
                    class="brainboost-btn"
                    onclick="bbChessRestart()">
                    ↻ Restart
                </button>

            </div>

            <div
                class="bb-chess-status"
                id="bbChessEngineStatus">
                Starting Stockfish AI engine...
            </div>

            <p class="bb-chess-help">
                You play as White. The computer plays as Black.
                Select a piece and then select its destination square.
            </p>

        </div>

    `);

    bbChessAddStyles();
    bbChessRender();
    bbChessStartEngine();
}

/* ---------------- CHESS STYLES ---------------- */

function bbChessAddStyles() {
    if (bb("bbChessStyles")) return;

    const style = document.createElement("style");

    style.id = "bbChessStyles";

    style.textContent = `

        .bb-chess-panel {
            width: 100%;
            max-width: 540px;
            margin: 20px auto;
        }

        .bb-chess-toolbar {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 12px;
            flex-wrap: wrap;
        }

        .bb-chess-toolbar label {
            font-weight: 700;
        }

        .bb-chess-board {
            display: grid;
            grid-template-columns: repeat(8, 1fr);
            width: 100%;
            aspect-ratio: 1 / 1;
            border: 5px solid #092b55;
            border-radius: 8px;
            overflow: hidden;
            box-sizing: border-box;
        }

        .bb-chess-square {
            border: none;
            padding: 0;
            margin: 0;
            display: flex;
            justify-content: center;
            align-items: center;
            aspect-ratio: 1;
            font-size: clamp(23px, 7vw, 48px);
            cursor: pointer;
            position: relative;
            line-height: 1;
            min-width: 0;
            min-height: 0;
        }

        .bb-chess-light {
            background: #f0d9b5;
        }

        .bb-chess-dark {
            background: #b58863;
        }

        .bb-chess-square.bb-selected {
            background: #facc15;
        }

        .bb-chess-square.bb-target::after {
            content: "";
            width: 25%;
            height: 25%;
            background: #166534;
            opacity: .65;
            border-radius: 50%;
            position: absolute;
            pointer-events: none;
        }

        .bb-chess-square.bb-capture::after {
            content: "";
            position: absolute;
            inset: 5%;
            border: 5px solid #166534;
            border-radius: 50%;
            opacity: .7;
            pointer-events: none;
        }

        .bb-chess-status {
            padding: 12px;
            margin: 10px 0;
            background: #eaf4ff;
            color: #092b55;
            border-radius: 8px;
            font-weight: 600;
        }

        .bb-chess-controls {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            margin-top: 14px;
        }

        .bb-chess-controls button {
            flex: 1;
        }

        .bb-chess-help {
            color: #64748b;
            font-size: 14px;
            line-height: 1.6;
            margin-top: 14px;
        }

        @media(max-width: 480px) {
            .bb-chess-square {
                font-size: 27px;
            }
        }

    `;

    document.head.appendChild(style);
}

/* ---------------- START STOCKFISH ---------------- */

function bbChessStartEngine() {
    const status = bb("bbChessEngineStatus");

    if (bbChessWorker) {
        bbChessWorker.terminate();
        bbChessWorker = null;
    }

    bbChessEngineReady = false;
    bbChessEnginePending = false;

    try {
        bbChessWorker = new Worker(bbChessEnginePath);

        bbChessWorker.onmessage = function(event) {
            const message = String(event.data || "").trim();

            if (message === "uciok") {
                bbChessWorker.postMessage("isready");
                return;
            }

            if (message === "readyok") {
                bbChessEngineReady = true;

                if (status) {
                    status.textContent =
                        "Stockfish AI is ready! ♟️";
                }

                if (bbChessEnginePending) {
                    bbChessEnginePending = false;
                    bbChessComputerMove();
                }

                return;
            }

            if (message.startsWith("bestmove")) {
                if (bbChessIgnoreNextBestMove) {
                    bbChessIgnoreNextBestMove = false;
                    bbChessThinking = false;

                    if (status) {
                        status.textContent =
                            "Chess AI is ready for your next move.";
                    }

                    return;
                }

                bbChessApplyComputerMove(message);
            }
        };

        bbChessWorker.onerror = function() {
            if (status) {
                status.textContent =
                    "Chess engine failed to load. Check the Stockfish files.";
            }

            bbChessThinking = false;
            bbChessEngineReady = false;

            bbChessRender();
        };

        bbChessWorker.postMessage("uci");

    } catch (error) {
        if (status) {
            status.textContent =
                "Could not start Stockfish: " + error.message;
        }
    }
}

/* ---------------- DIFFICULTY ---------------- */

function bbSetChessDifficulty(level) {
    if (!["easy", "medium", "hard"].includes(level)) {
        return;
    }

    bbChessDifficulty = level;

    const status = bb("bbChessEngineStatus");

    if (status) {
        status.textContent =
            "Difficulty set to " + level.toUpperCase();
    }
}

/* ---------------- RENDER CHESSBOARD ---------------- */

function bbChessRender() {
    const boardElement = bb("bbChessBoard");

    if (!boardElement || !bbChessGame) return;

    const board = bbChessGame.board();
    const files = "abcdefgh";

    const selectedMoves = bbChessSelected
        ? bbChessGame.moves({
            square: bbChessSelected,
            verbose: true
        })
        : [];

    const symbols = {
        wk: "♔",
        wq: "♕",
        wr: "♖",
        wb: "♗",
        wn: "♘",
        wp: "♙",

        bk: "♚",
        bq: "♛",
        br: "♜",
        bb: "♝",
        bn: "♞",
        bp: "♟"
    };

    let html = "";

    board.forEach((row, rowIndex) => {
        row.forEach((piece, colIndex) => {

            const square =
                files[colIndex] + (8 - rowIndex);

            const light =
                (rowIndex + colIndex) % 2 === 0;

            let classes =
                "bb-chess-square " +
                (light
                    ? "bb-chess-light"
                    : "bb-chess-dark");

            if (square === bbChessSelected) {
                classes += " bb-selected";
            }

            const target = selectedMoves.find(
                move => move.to === square
            );

            if (target) {
                classes += target.captured
                    ? " bb-capture"
                    : " bb-target";
            }

            const symbol = piece
                ? symbols[piece.color + piece.type] || ""
                : "";

            html += `
                <button
                    type="button"
                    class="${classes}"
                    onclick="bbChessClick('${square}')"
                    aria-label="${square}">
                    ${symbol}
                </button>
            `;
        });
    });

    boardElement.innerHTML = html;

    const status = bb("bbChessStatus");

    if (!status) return;

    if (bbChessGame.in_checkmate()) {

        status.textContent =
            bbChessGame.turn() === "w"
                ? "Checkmate! Computer wins."
                : "Checkmate! Congratulations, you win! 🎉";

        bbChessGameOver = true;

    } else if (bbChessGame.in_draw()) {

        status.textContent = "Game drawn!";
        bbChessGameOver = true;

    } else if (bbChessThinking) {

        status.textContent =
            "Computer is thinking... 🤖";

    } else if (bbChessGame.in_check()) {

        status.textContent =
            "Check! " +
            (bbChessGame.turn() === "w"
                ? "Your king"
                : "Computer's king") +
            " is under attack.";

    } else {

        status.textContent =
            bbChessGame.turn() === "w"
                ? "Your turn — White ♙"
                : "Computer's turn — Black ♟";
    }
}

/* ---------------- STUDENT MOVE ---------------- */

function bbChessClick(square) {
    if (
        !bbChessGame ||
        bbChessGameOver ||
        bbChessThinking ||
        bbChessIgnoreNextBestMove ||
        bbChessGame.turn() !== "w"
    ) {
        return;
    }

    const piece = bbChessGame.get(square);

    if (bbChessSelected) {
        const moves = bbChessGame.moves({
            square: bbChessSelected,
            verbose: true
        });

        const chosen = moves.find(
            move => move.to === square
        );

        if (chosen) {
            try {
                bbChessGame.move({
                    from: bbChessSelected,
                    to: square,
                    promotion: "q"
                });

                bbChessSelected = null;

                bbChessRender();

                if (!bbChessGameOver) {
                    bbChessComputerMove();
                }

                return;

            } catch (error) {
                console.error("Student move error:", error);
            }
        }
    }

    if (piece && piece.color === "w") {
        bbChessSelected = square;
    } else {
        bbChessSelected = null;
    }

    bbChessRender();
}

/* ---------------- COMPUTER MOVE ---------------- */

function bbChessComputerMove() {
    if (
        !bbChessGame ||
        bbChessGameOver ||
        bbChessGame.turn() !== "b"
    ) {
        return;
    }

    if (!bbChessWorker) {
        const status = bb("bbChessEngineStatus");

        if (status) {
            status.textContent =
                "Stockfish engine is not available.";
        }

        return;
    }

    if (!bbChessEngineReady) {
        bbChessEnginePending = true;

        const status = bb("bbChessEngineStatus");

        if (status) {
            status.textContent =
                "Waiting for Stockfish to initialize...";
        }

        return;
    }

    const settings = {
        easy: {
            skill: 2,
            depth: 5
        },

        medium: {
            skill: 8,
            depth: 10
        },

        hard: {
            skill: 18,
            depth: 14
        }
    };

    const level = settings[bbChessDifficulty];

    bbChessThinking = true;

    bbChessRender();

    const status = bb("bbChessEngineStatus");

    if (status) {
        status.textContent =
            "Stockfish is calculating its next move...";
    }

    bbChessWorker.postMessage(
        "setoption name Skill Level value " + level.skill
    );

    bbChessWorker.postMessage(
        "position fen " + bbChessGame.fen()
    );

    bbChessWorker.postMessage(
        "go depth " + level.depth
    );
}

/* ---------------- APPLY COMPUTER MOVE ---------------- */

function bbChessApplyComputerMove(message) {
    if (!bbChessGame) return;

    const match = message.match(
        /bestmove ([a-h][1-8][a-h][1-8][qrbn]?)/
    );

    if (!match) {
        bbChessThinking = false;
        bbChessRender();
        return;
    }

    const move = match[1];

    try {
        bbChessGame.move({
            from: move.substring(0, 2),
            to: move.substring(2, 4),
            promotion: move.length === 5
                ? move[4]
                : "q"
        });

    } catch (error) {
        console.error(
            "Computer move error:",
            error
        );
    }

    bbChessThinking = false;

    bbChessRender();

    const status = bb("bbChessEngineStatus");

    if (status) {
        status.textContent =
            "Computer move completed.";
    }
}

/* ---------------- UNDO ---------------- */

function bbChessUndo() {
    if (
        !bbChessGame ||
        bbChessThinking ||
        bbChessEnginePending ||
        bbChessIgnoreNextBestMove
    ) {
        return;
    }

    if (bbChessGame.history().length === 0) {
        return;
    }

    bbChessGame.undo();

    if (
        bbChessGame.turn() === "b" &&
        bbChessGame.history().length > 0
    ) {
        bbChessGame.undo();
    }

    bbChessSelected = null;
    bbChessGameOver = false;

    bbChessRender();
}

/* ---------------- RESTART ---------------- */

function bbChessRestart() {
    if (!bbChessGame) return;

    if (bbChessThinking && bbChessWorker) {
        bbChessIgnoreNextBestMove = true;
        bbChessWorker.postMessage("stop");
    }

    bbChessGame.reset();

    bbChessSelected = null;
    bbChessThinking = false;
    bbChessEnginePending = false;
    bbChessGameOver = false;

    bbChessRender();

    const status = bb("bbChessEngineStatus");

    if (status) {
        status.textContent =
            "New game started. You play White!";
    }
}

/* =========================================================
   3. ONLINE ASSESSMENTS
========================================================= */

function bbOpenTests() {
    bbShowWorkspace("📝 Online Assessment", `

        <p>
            Choose a subject and difficulty to start your test.
        </p>

        <label for="bbSubject">Subject</label>

        <select class="bb-select" id="bbSubject">
            <option value="Mathematics">Mathematics</option>
            <option value="Science">Science</option>
            <option value="English">English</option>
            <option value="GK">General Knowledge</option>
            <option value="Verbal">Verbal Ability</option>
        </select>

        <label for="bbLevel">Difficulty</label>

        <select class="bb-select" id="bbLevel">
            <option value="easy">Easy</option>
            <option value="medium">Medium</option>
            <option value="hard">Hard</option>
        </select>

        <button
            class="brainboost-btn"
            onclick="bbLoadQuestions()">
            Start Test
        </button>

        <div id="bbQuizArea"></div>

    `);
}

async function bbLoadQuestions() {
    const subject = bb("bbSubject")?.value;
    const level = bb("bbLevel")?.value;
    const area = bb("bbQuizArea");

    if (!area) return;

    area.innerHTML = `
        <div class="bb-loading">
            Loading questions...
        </div>
    `;

    try {
        const data = await bbRequest(
            `${BB_API}/questions?subject=${encodeURIComponent(subject)}&level=${encodeURIComponent(level)}`
        );

        bbCurrentQuestions = data.questions || [];

        if (!bbCurrentQuestions.length) {
            area.innerHTML = `
                <div class="bb-empty">
                    No questions available right now.
                </div>
            `;

            return;
        }

        area.innerHTML = bbCurrentQuestions.map(
            (question, index) => `

                <div class="bb-question">

                    <h4>
                        ${index + 1}.
                        ${bbEscape(question.question)}
                    </h4>

                    ${(question.options || []).map(
                        (option, optionIndex) => `

                            <label class="bb-option">

                                <input
                                    type="radio"
                                    name="bbq${index}"
                                    value="${optionIndex}"
                                >

                                ${bbEscape(option)}

                            </label>

                        `
                    ).join("")}

                </div>

            `
        ).join("") + `

            <button
                class="brainboost-btn"
                id="bbSubmitTestButton"
                onclick="bbSubmitTest()">
                Submit Test
            </button>

        `;

    } catch (error) {
        area.innerHTML = `
            <div class="bb-result bb-error">
                ${bbEscape(error.message)}
            </div>
        `;
    }
}

async function bbSubmitTest() {
    if (!bbCurrentQuestions.length) {
        return;
    }

    const submitButton = bb("bbSubmitTestButton");

    if (submitButton) {
        submitButton.disabled = true;
    }

    let score = 0;

    bbCurrentQuestions.forEach((question, index) => {
        const selected = document.querySelector(
            `input[name="bbq${index}"]:checked`
        );

        if (
            selected &&
            Number(selected.value) === Number(question.answer)
        ) {
            score++;
        }
    });

    const maxScore = bbCurrentQuestions.length;

    const percentage = maxScore
        ? Math.round(score / maxScore * 100)
        : 0;

    try {
        await bbSaveScore({
            activity_type: "online_test",
            activity_name: "Online Assessment",
            score,
            max_score: maxScore,
            feedback: `${percentage}% achieved`
        });

        const area = bb("bbQuizArea");

        area.innerHTML += `

            <div class="bb-result bb-success">

                <h3>Test Completed! 🎉</h3>

                <h2>${score} / ${maxScore}</h2>

                <p>Your score: ${percentage}%</p>

            </div>

        `;

    } catch (error) {
        const area = bb("bbQuizArea");

        area.innerHTML += `
            <div class="bb-result bb-error">
                Your score could not be saved:
                ${bbEscape(error.message)}
            </div>
        `;

        if (submitButton) {
            submitButton.disabled = false;
        }
    }
}

/* =========================================================
   SAVE STUDENT SCORE
========================================================= */

async function bbSaveScore(payload) {
    return bbRequest(`${BB_API}/score`, {
        method: "POST",

        body: JSON.stringify({
            student_id: bbStudentId,
            ...payload
        })
    });
}

/* =========================================================
   4. VERBAL & SPOKEN ENGLISH PRACTICE
========================================================= */

function bbOpenSpeaking() {
    bbStopSpeaking();

    bbShowWorkspace(
        "🎤 Verbal & Spoken English Practice",
        `

        <div class="bb-notice">
            Speak clearly about any topic.
            Your browser may ask for microphone permission.
        </div>

        <label for="bbSpeakingTopic">
            Choose a topic
        </label>

        <select class="bb-select" id="bbSpeakingTopic">
            <option>My School</option>
            <option>My Favourite Teacher</option>
            <option>My Hobbies</option>
            <option>Importance of Education</option>
            <option>My Future Dream</option>
            <option>Environment Protection</option>
            <option>Technology in Education</option>
            <option>Importance of Sports</option>
            <option>My Best Friend</option>
        </select>

        <button
            class="brainboost-btn"
            onclick="bbStartSpeaking()">
            🎙️ Start Speaking
        </button>

        <button
            class="brainboost-btn"
            onclick="bbStopSpeaking()">
            Stop
        </button>

        <textarea
            class="bb-textarea"
            id="bbTranscript"
            placeholder="Your speech transcript will appear here. You can also type your answer.">
        </textarea>

        <button
            class="brainboost-btn"
            onclick="bbEvaluateSpeaking()">
            Evaluate Practice
        </button>

        <div id="bbSpeakingResult"></div>

    `);
}

function bbStartSpeaking() {
    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        alert(
            "Speech recognition is not supported in this browser. You can type your answer instead."
        );

        return;
    }

    if (bbSpeechRecognition) {
        bbStopSpeaking();
    }

    bbSpeechRecognition = new SpeechRecognition();

    bbSpeechRecognition.lang = "en-IN";
    bbSpeechRecognition.continuous = true;
    bbSpeechRecognition.interimResults = true;

    bbSpeechRecognition.onresult = event => {
        let transcript = "";

        for (
            let i = 0;
            i < event.results.length;
            i++
        ) {
            transcript +=
                event.results[i][0].transcript + " ";
        }

        const input = bb("bbTranscript");

        if (input) {
            input.value = transcript.trim();
        }
    };

    bbSpeechRecognition.onerror = event => {
        const result = bb("bbSpeakingResult");

        if (result) {
            result.textContent =
                "Speech recognition error: " + event.error;
        }
    };

    bbSpeechRecognition.onend = () => {
        // Browser may end recognition automatically.
    };

    try {
        bbSpeechRecognition.start();

        const result = bb("bbSpeakingResult");

        if (result) {
            result.textContent =
                "Listening... Start speaking now.";
        }

    } catch (error) {
        console.error(error);
    }
}

function bbStopSpeaking() {
    if (bbSpeechRecognition) {
        try {
            bbSpeechRecognition.stop();
        } catch (error) {
            console.warn(error);
        }

        bbSpeechRecognition = null;
    }
}

async function bbEvaluateSpeaking() {
    const text = bb("bbTranscript")?.value.trim();
    const topic = bb("bbSpeakingTopic")?.value;

    if (!text) {
        alert("Please speak or type your answer first.");
        return;
    }

    const result = bb("bbSpeakingResult");

    if (!result) return;

    bbStopSpeaking();

    result.innerHTML = `
        <div class="bb-loading">
            Evaluating your practice...
        </div>
    `;

    try {
        const data = await bbRequest(
            `${BB_API}/speaking-evaluate`,
            {
                method: "POST",

                body: JSON.stringify({
                    student_id: bbStudentId,
                    topic,
                    transcript: text
                })
            }
        );

        result.innerHTML = `

            <div class="bb-result bb-success">

                <h3>Practice Result</h3>

                <h2>
                    ${bbEscape(data.score ?? 0)} / 100
                </h2>

                <p>
                    Word count:
                    ${bbEscape(data.word_count ?? 0)}
                </p>

                <h4>Suggestions</h4>

                <ul>
                    ${(data.suggestions || []).map(
                        item => `
                            <li>${bbEscape(item)}</li>
                        `
                    ).join("")}
                </ul>

                <p>
                    ${bbEscape(data.notice || "")}
                </p>

            </div>

        `;

        try {
            await bbSaveScore({
                activity_type: "verbal",
                activity_name: "Spoken English Practice",
                score: Number(data.score || 0),
                max_score: 100,
                feedback: "Topic: " + topic
            });

        } catch (saveError) {
            result.innerHTML += `
                <div class="bb-result bb-warning">
                    Practice evaluated, but the score could not be saved:
                    ${bbEscape(saveError.message)}
                </div>
            `;
        }

    } catch (error) {
        result.innerHTML = `
            <div class="bb-result bb-error">
                ${bbEscape(error.message)}
            </div>
        `;
    }
}

/* =========================================================
   5. STUDENT PROGRESS REPORT
========================================================= */

async function bbOpenProgress() {
    if (!bbRequireStudent()) return;

    bbShowWorkspace(
        "📊 Student Progress Report",
        `
            <div class="bb-loading">
                Loading your report...
            </div>
        `
    );

    try {
        const data = await bbRequest(
            `${BB_API}/report/${bbStudentId}`
        );

        const scores = data.scores || [];
        const feedback = data.feedback || [];

        const average = scores.length
            ? Math.round(
                scores.reduce(
                    (sum, item) => {
                        return sum +
                            (
                                Number(item.score || 0) /
                                Math.max(
                                    1,
                                    Number(item.max_score || 1)
                                )
                            ) * 100;
                    },
                    0
                ) / scores.length
            )
            : 0;

        bb("bbWorkspaceContent").innerHTML = `

            <div class="bb-result">

                <h3>
                    ${bbEscape(bbStudentName)}'s Progress
                </h3>

                <h2>${average}%</h2>

                <p>Average activity score</p>

                <div class="bb-progress-track">

                    <div
                        class="bb-progress-fill"
                        style="width:${average}%">
                    </div>

                </div>

                <p>
                    Total activities: ${scores.length}
                </p>

            </div>

            <h3>Activity History</h3>

            ${
                scores.length
                    ? scores.map(item => `

                        <div class="bb-report-row">

                            <span>
                                ${bbEscape(
                                    item.activity_name ||
                                    item.activity_type
                                )}
                            </span>

                            <strong>
                                ${bbEscape(item.score)}
                                /
                                ${bbEscape(item.max_score)}
                            </strong>

                        </div>

                    `).join("")
                    : `
                        <div class="bb-empty">
                            No scores recorded yet.
                            Complete an activity to see your progress.
                        </div>
                    `
            }

            <h3>Teacher Feedback</h3>

            ${
                feedback.length
                    ? feedback.map(item => `

                        <div class="bb-result">

                            <strong>
                                ${bbEscape(item.teacher_name)}
                            </strong>

                            <p>
                                ${bbEscape(item.message)}
                            </p>

                            <small>
                                ${bbEscape(item.category || "")}
                                ·
                                ${bbEscape(item.rating || "")}/5
                            </small>

                        </div>

                    `).join("")
                    : `
                        <div class="bb-empty">
                            No teacher feedback yet.
                        </div>
                    `
            }

        `;

    } catch (error) {
        bb("bbWorkspaceContent").innerHTML = `
            <div class="bb-result bb-error">
                ${bbEscape(error.message)}
            </div>
        `;
    }
}

/* =========================================================
   6. TEACHER FEEDBACK
========================================================= */

function bbOpenFeedback() {
    bbShowWorkspace("👩‍🏫 Teacher Feedback", `

        <p>
            Share your learning experience and feedback.
        </p>

        <label for="bbTeacherName">
            Teacher name
        </label>

        <input
            class="bb-input"
            id="bbTeacherName"
            placeholder="Enter teacher name"
        >

        <label for="bbFeedbackCategory">
            Feedback category
        </label>

        <select
            class="bb-select"
            id="bbFeedbackCategory">
            <option>Teaching Quality</option>
            <option>Classroom Activities</option>
            <option>Communication</option>
            <option>Learning Support</option>
            <option>Overall Experience</option>
        </select>

        <label for="bbFeedbackRating">
            Rating
        </label>

        <select
            class="bb-select"
            id="bbFeedbackRating">
            <option value="5">5 - Excellent</option>
            <option value="4">4 - Very Good</option>
            <option value="3">3 - Good</option>
            <option value="2">2 - Needs Improvement</option>
            <option value="1">1 - Poor</option>
        </select>

        <label for="bbFeedbackMessage">
            Your feedback
        </label>

        <textarea
            class="bb-textarea"
            id="bbFeedbackMessage"
            placeholder="Write your feedback...">
        </textarea>

        <button
            class="brainboost-btn"
            onclick="bbSubmitFeedback()">
            Submit Feedback
        </button>

        <div id="bbFeedbackResult"></div>

    `);
}

async function bbSubmitFeedback() {
    const teacher =
        bb("bbTeacherName")?.value.trim();

    const message =
        bb("bbFeedbackMessage")?.value.trim();

    const result = bb("bbFeedbackResult");

    if (!result) return;

    if (!teacher || !message) {
        result.innerHTML = `
            <div class="bb-result bb-warning">
                Please complete all fields.
            </div>
        `;

        return;
    }

    try {
        await bbRequest(`${BB_API}/feedback`, {
            method: "POST",

            body: JSON.stringify({
                student_id: bbStudentId,
                teacher_name: teacher,
                category: bb("bbFeedbackCategory").value,
                rating: Number(
                    bb("bbFeedbackRating").value
                ),
                message
            })
        });

        result.innerHTML = `
            <div class="bb-result bb-success">
                Thank you! Your feedback has been submitted.
            </div>
        `;

    } catch (error) {
        result.innerHTML = `
            <div class="bb-result bb-error">
                ${bbEscape(error.message)}
            </div>
        `;
    }
}

/* =========================================================
   INITIALIZE BRAINBOOST
========================================================= */

document.addEventListener("DOMContentLoaded", () => {

    // Student profile registration
    bb("bbStartButton")?.addEventListener(
        "click",
        bbStart
    );

    // BrainBoost activity cards
    document.querySelectorAll(
        "[data-bb-action]"
    ).forEach(card => {

        card.addEventListener("click", () => {
            bbOpenActivity(
                card.dataset.bbAction
            );
        });

    });

    // Close workspace
    bb("bbCloseWorkspace")?.addEventListener(
        "click",
        bbClose
    );

});
