const inputMessage = document.getElementById("inputMessage");
const sendBtn = document.getElementById("sendBtn");
const chatbox = document.getElementById("chatbox");


function appendMessage(text,sender){
    const msgDiv =document.createElement("div");
    msgDiv.classList.add("message",sender);

    const textBubble=document.createElement("span");
    textBubble.classList.add("text-bubble");
    textBubble.textContent=text;

    if(sender=="bot"){
        const iconImg=document.createElement("img");
        iconImg.src="Lingo logo.jpg"
        iconImg.classList.add("bot-chat-logo");
        iconImg.alt="bot logo";
        msgDiv.appendChild(iconImg);
    }

    msgDiv.appendChild(textBubble);
    chatbox.appendChild(msgDiv);
    chatbox.scrollTop=chatbox.scrollHeight;
}



async function sendMessage(){
    const message=inputMessage.value.trim();

    if(!message) return ; 
    appendMessage(message,"user");
    inputMessage.value = '';
    sendBtn.disabled=true;


    try {
        const response = await fetch('http://127.0.0.1:8000/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message }),
        });

    const data = await response.json();

        // Read the actual FastAPI error message instead of a generic network error
        if (!response.ok) {
            throw new Error(data.detail || `Server error (${response.status})`);
        }

        appendMessage(data.reply, "bot");

    } catch (error) {
        console.error("Chat error:", error);
        appendMessage(`Error: ${error.message}`, "bot");
    } finally {
        sendBtn.disabled = false;
        inputMessage.focus();
    }
}
// event
sendBtn.addEventListener("click",sendMessage)
inputMessage.addEventListener("keypress",function (e){
    if (e.key === "Enter") sendMessage();
})