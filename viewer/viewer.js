// Show one COPC point cloud with Potree, or the list of the published point clouds.
//
// viewer/index.html?cloud=<url> shows the COPC file at <url>.
// viewer/index.html without a cloud shows the list in clouds.json.

const cloudUrl = new URLSearchParams(window.location.search).get("cloud");

if (cloudUrl) {
	showCloud(cloudUrl);
} else {
	showCatalog();
}

function showCloud(url) {
	document.getElementById("viewer").hidden = false;
	const viewer = new Potree.Viewer(document.getElementById("potree_render_area"));
	viewer.setEDLEnabled(true);
	viewer.setFOV(60);
	viewer.setPointBudget(2_000_000);
	viewer.loadSettingsFromURL();
	viewer.loadGUI(() => {
		viewer.setLanguage("en");
		$("#menu_appearance").next().show();
	});

	const name = url.split("/").pop();
	Potree.loadPointCloud(url, name, (event) => {
		viewer.scene.addPointCloud(event.pointcloud);
		const material = event.pointcloud.material;
		material.size = 1;
		material.pointSizeType = Potree.PointSizeType.ADAPTIVE;
		material.activeAttributeName = "rgba";
		viewer.fitToScreen(0.5);
	});
	window.viewer = viewer;
}

async function showCatalog() {
	document.getElementById("catalog").hidden = false;
	const list = document.getElementById("cloud-list");
	const response = await fetch("clouds.json");
	const clouds = await response.json();
	for (const cloud of clouds) {
		const link = document.createElement("a");
		link.href = "?cloud=" + encodeURIComponent(cloud.url);
		link.textContent = cloud.name;
		const item = document.createElement("li");
		item.append(link);
		if (cloud.description) {
			item.append(" – " + cloud.description);
		}
		list.append(item);
	}
	if (clouds.length === 0) {
		list.textContent = "No point clouds are published yet.";
	}
}
