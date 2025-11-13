/**
 * D3.js Callflow Visualization
 * Renders telecom protocol flows in a sequence diagram format
 */

let svg, g, zoom;
const margin = { top: 50, right: 50, bottom: 50, left: 50 };
const participantSpacing = 200;
const messageHeight = 40;
const participantWidth = 150;

function renderCallflow(data) {
    // Clear existing visualization
    d3.select("#callflowVisualization").selectAll("*").remove();

    const flows = data.flows || [];
    const participants = data.participants || [];

    // Filter flows based on selected protocols
    const activeFilters = getActiveFilters();
    const filteredFlows = flows.filter(flow => activeFilters.includes(flow.type));

    if (filteredFlows.length === 0) {
        d3.select("#callflowVisualization")
            .append("div")
            .attr("class", "text-center p-5")
            .html('<i class="fas fa-info-circle fa-3x text-muted"></i><p class="mt-3">No flows to display. Adjust filters or upload a different file.</p>');
        return;
    }

    // Calculate dimensions
    const width = Math.max(1000, participants.length * participantSpacing + margin.left + margin.right);
    const height = filteredFlows.length * messageHeight + margin.top + margin.bottom + 200;

    // Create SVG
    svg = d3.select("#callflowVisualization")
        .append("svg")
        .attr("width", "100%")
        .attr("height", height)
        .attr("viewBox", `0 0 ${width} ${height}`)
        .attr("preserveAspectRatio", "xMidYMid meet");

    // Add zoom behavior
    zoom = d3.zoom()
        .scaleExtent([0.5, 3])
        .on("zoom", (event) => {
            g.attr("transform", event.transform);
        });

    svg.call(zoom);

    // Create main group
    g = svg.append("g")
        .attr("transform", `translate(${margin.left},${margin.top})`);

    // Draw participants
    drawParticipants(participants);

    // Draw flows
    drawFlows(filteredFlows, participants);
}

function drawParticipants(participants) {
    const participantGroup = g.append("g").attr("class", "participants");

    participants.forEach((participant, index) => {
        const x = index * participantSpacing;

        // Participant header box
        participantGroup.append("rect")
            .attr("x", x - participantWidth / 2)
            .attr("y", -40)
            .attr("width", participantWidth)
            .attr("height", 35)
            .attr("fill", "#007bff")
            .attr("stroke", "#0056b3")
            .attr("stroke-width", 2)
            .attr("rx", 5);

        // Participant label
        participantGroup.append("text")
            .attr("x", x)
            .attr("y", -15)
            .attr("text-anchor", "middle")
            .attr("fill", "white")
            .attr("font-weight", "bold")
            .attr("font-size", "12px")
            .text(truncateText(participant, 20));

        // Lifeline
        participantGroup.append("line")
            .attr("x1", x)
            .attr("y1", 0)
            .attr("x2", x)
            .attr("y2", 10000) // Long enough for all messages
            .attr("stroke", "#ccc")
            .attr("stroke-width", 2)
            .attr("stroke-dasharray", "5,5");
    });
}

function drawFlows(flows, participants) {
    const flowGroup = g.append("g").attr("class", "flows");

    flows.forEach((flow, index) => {
        const y = index * messageHeight;

        const srcIndex = participants.indexOf(flow.source);
        const dstIndex = participants.indexOf(flow.destination);

        if (srcIndex === -1 || dstIndex === -1) {
            return; // Skip if participant not found
        }

        const x1 = srcIndex * participantSpacing;
        const x2 = dstIndex * participantSpacing;

        // Determine arrow direction
        const direction = x1 < x2 ? 1 : -1;

        // Draw arrow line
        const line = flowGroup.append("line")
            .attr("x1", x1)
            .attr("y1", y)
            .attr("x2", x2)
            .attr("y2", y)
            .attr("stroke", getProtocolColorHex(flow.type))
            .attr("stroke-width", 2)
            .attr("marker-end", `url(#arrow-${flow.type})`)
            .attr("class", "flow-line")
            .style("cursor", "pointer")
            .on("click", () => showPacketDetails(flow))
            .on("mouseover", function() {
                d3.select(this).attr("stroke-width", 4);
            })
            .on("mouseout", function() {
                d3.select(this).attr("stroke-width", 2);
            });

        // Message label background
        const midX = (x1 + x2) / 2;
        const textBg = flowGroup.append("rect")
            .attr("x", midX - 80)
            .attr("y", y - 18)
            .attr("width", 160)
            .attr("height", 20)
            .attr("fill", "white")
            .attr("stroke", getProtocolColorHex(flow.type))
            .attr("stroke-width", 1)
            .attr("rx", 3)
            .style("cursor", "pointer")
            .on("click", () => showPacketDetails(flow));

        // Message label
        const text = flowGroup.append("text")
            .attr("x", midX)
            .attr("y", y - 3)
            .attr("text-anchor", "middle")
            .attr("font-size", "11px")
            .attr("font-weight", "bold")
            .attr("fill", "#333")
            .style("cursor", "pointer")
            .text(truncateText(flow.message, 25))
            .on("click", () => showPacketDetails(flow));

        // Timestamp label
        flowGroup.append("text")
            .attr("x", -10)
            .attr("y", y + 4)
            .attr("text-anchor", "end")
            .attr("font-size", "9px")
            .attr("fill", "#666")
            .text(formatTimestamp(flow.timestamp));
    });

    // Define arrow markers
    const defs = svg.append("defs");
    const protocols = ['SIP', 'RTP', 'GTP', 'DIAMETER', 'HTTP2'];

    protocols.forEach(protocol => {
        defs.append("marker")
            .attr("id", `arrow-${protocol}`)
            .attr("viewBox", "0 0 10 10")
            .attr("refX", 9)
            .attr("refY", 5)
            .attr("markerWidth", 6)
            .attr("markerHeight", 6)
            .attr("orient", "auto")
            .append("path")
            .attr("d", "M 0 0 L 10 5 L 0 10 z")
            .attr("fill", getProtocolColorHex(protocol));
    });
}

function getProtocolColorHex(protocol) {
    const colors = {
        'SIP': '#0d6efd',      // blue
        'RTP': '#198754',      // green
        'GTP': '#0dcaf0',      // cyan
        'DIAMETER': '#ffc107', // yellow
        'HTTP2': '#dc3545'     // red
    };
    return colors[protocol] || '#6c757d';
}

function truncateText(text, maxLength) {
    if (!text) return '';
    return text.length > maxLength ? text.substring(0, maxLength) + '...' : text;
}

function formatTimestamp(timestamp) {
    const date = new Date(timestamp * 1000);
    return date.toISOString().split('T')[1].split('Z')[0];
}

function resetZoom() {
    if (svg && zoom) {
        svg.transition()
            .duration(750)
            .call(zoom.transform, d3.zoomIdentity);
    }
}
