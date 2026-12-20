// A Streamlit trigger sends a single slice. Python returns the next offset.
export default function ({ parentElement, data, setTriggerValue }) {
  const root = parentElement.querySelector(".sv-uploader");
  const find = selector => root.querySelector(selector);
  const drop = find(".sv-drop");
  const input = find("input");
  const panel = find(".sv-transfer");
  const remove = find(".sv-remove");
  const error = find('[role="alert"]');
  const progress = find("progress");
  const limit = data.limit / 1048576;
  find(".sv-types").textContent = limit + " MB per file · MP4, AVI, MOV";

  function display(name, size, received) {
    const complete = received === size;
    panel.hidden = false;
    drop.hidden = true;
    find(".sv-file strong").textContent = name;
    find('[role="status"]').textContent = (size / 1048576).toFixed(1) + " MB · " +
      (complete ? "Ready" : "Uploading " + Math.floor(received * 100 / size) + "%");
    progress.hidden = complete;
    progress.max = size;
    progress.value = received;
    remove.textContent = complete ? "Remove" : "Cancel";
  }

  function reset(message = "") {
    clearTimeout(root.watchdog);
    root.transfer = null;
    panel.hidden = true;
    drop.hidden = false;
    error.textContent = message;
    input.value = "";
  }

  function cancel() {
    reset();
    setTriggerValue("chunk", { action: "clear" });
  }

  function send(offset) {
    const transfer = root.transfer;
    if (!transfer || transfer.offset === offset) return;
    transfer.offset = offset;
    const { file, id } = transfer;
    const reader = new FileReader();
    reader.onload = () => {
      if (root.transfer !== transfer) return;
      setTriggerValue("chunk", {
        id, name: file.name, size: file.size, offset,
        payload: reader.result.split(",")[1]
      });
    };
    reader.onerror = () => reset("Could not read this file. Please try again.");
    reader.readAsDataURL(file.slice(offset, offset + data.chunkSize));
    clearTimeout(root.watchdog);
    root.watchdog = setTimeout(() => {
      if (root.transfer === transfer) {
        cancel();
        error.textContent = "Upload timed out. Check your connection and try again.";
      }
    }, 60000);
  }

  function select(file) {
    if (!file || root.transfer) return;
    if (!/\.(mp4|mov|avi)$/i.test(file.name) || !file.size || file.size > data.limit) {
      reset("Choose a non-empty MP4, AVI or MOV up to " + limit + " MB.");
      return;
    }
    error.textContent = "";
    root.transfer = { file, id: crypto.getRandomValues(new Uint32Array(4)).join("-") };
    display(file.name, file.size, 0);
    send(0);
  }

  input.onchange = () => select(input.files[0]);
  drop.onclick = event => { if (event.target !== input) input.click(); };
  drop.ondragover = event => { event.preventDefault(); drop.classList.add("over"); };
  drop.ondragleave = () => drop.classList.remove("over");
  drop.ondrop = event => {
    event.preventDefault();
    drop.classList.remove("over");
    select(event.dataTransfer.files[0]);
  };
  remove.onclick = cancel;

  if (data.error) {
    reset(data.error);
  } else if (data.id) {
    display(data.name, data.size, data.received);
    if (data.received === data.size) {
      clearTimeout(root.watchdog);
      root.transfer = null;
    } else if (root.transfer?.id === data.id) {
      send(data.received);
    } else {
      cancel();
    }
  } else if (!root.transfer) {
    reset();
  }
}
