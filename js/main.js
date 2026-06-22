// 图片上传识别
document.getElementById("imgUpload").addEventListener("change", async function(e){
    let file = e.target.files[0];
    if(!file) return;
    let formData = new FormData();
    formData.append("img", file);
    let res = await fetch("/detect", {method:"POST", body:formData});
    let data = await res.json();
    document.getElementById("imgShow").innerHTML = `<img src="${data.img_url}">`;
    document.getElementById("detectText").innerText = data.detect_result.join("、");
})

// 问答发送
async function sendChat(){
    let q = document.getElementById("userInput").value;
    if(!q.trim()) return;
    let res = await fetch("/chat", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({question: q})
    })
    let data = await res.json();
    document.getElementById("replyBox").innerText = data.reply;
}