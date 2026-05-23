import json
import os

html_template = '''<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Melbourne Stadium Interactive Dashboard</title>
    
    <!-- Google Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    
    <!-- Leaflet CSS -->
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

    <style>
        :root {
            /* Light Theme */
            --bg-body: #f1f5f9;
            --bg-panel: rgba(255, 255, 255, 0.85);
            --bg-element: #ffffff;
            --text-main: #0f172a;
            --text-sub: #64748b;
            --border: rgba(226, 232, 240, 0.8);
            --primary: #2563eb;
            --primary-hover: #1d4ed8;
            --accent: #f59e0b;
            --success: #10b981;
            --danger: #ef4444;
            --shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1);
            --glass-blur: blur(16px);
            --chart-bar-bg: #e2e8f0;
            --scrollbar-bg: #f1f5f9;
            --scrollbar-thumb: #cbd5e1;
        }

        [data-theme="dark"] {
            /* Dark Theme */
            --bg-body: #020617;
            --bg-panel: rgba(15, 23, 42, 0.85);
            --bg-element: #1e293b;
            --text-main: #f8fafc;
            --text-sub: #94a3b8;
            --border: rgba(51, 65, 85, 0.8);
            --primary: #3b82f6;
            --primary-hover: #60a5fa;
            --accent: #fbbf24;
            --success: #34d399;
            --danger: #f87171;
            --shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.5), 0 8px 10px -6px rgba(0, 0, 0, 0.3);
            --chart-bar-bg: #334155;
            --scrollbar-bg: #0f172a;
            --scrollbar-thumb: #475569;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Inter', sans-serif;
        }

        body {
            background-color: var(--bg-body);
            color: var(--text-main);
            overflow: hidden; /* Prevent body scroll */
            transition: background-color 0.3s, color 0.3s;
        }

        /* Layout */
        .app-container {
            display: flex;
            height: 100vh;
            width: 100vw;
            position: relative;
        }

        /* Map Container */
        #map {
            flex-grow: 1;
            height: 100%;
            z-index: 1;
        }

        /* Sidebar Overlay */
        .sidebar {
            position: absolute;
            top: 20px;
            left: 20px;
            bottom: 20px;
            width: 400px;
            background: var(--bg-panel);
            backdrop-filter: var(--glass-blur);
            -webkit-backdrop-filter: var(--glass-blur);
            border: 1px solid var(--border);
            border-radius: 24px;
            z-index: 1000;
            display: flex;
            flex-direction: column;
            box-shadow: var(--shadow);
            transition: transform 0.4s cubic-bezier(0.4, 0, 0.2, 1), background 0.3s, border-color 0.3s;
            overflow: hidden;
        }

        /* Sidebar Toggle Behavior */
        .sidebar.collapsed {
            transform: translateX(calc(-100% - 40px));
        }

        .sidebar-toggle {
            position: absolute;
            top: 40px;
            left: 440px; /* sidebar width + margin + padding */
            z-index: 1000;
            background: var(--bg-element);
            border: 1px solid var(--border);
            color: var(--text-main);
            width: 40px;
            height: 40px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            box-shadow: var(--shadow);
            transition: left 0.4s cubic-bezier(0.4, 0, 0.2, 1), transform 0.3s, background 0.3s;
        }
        .sidebar-toggle:hover {
            transform: scale(1.05);
            color: var(--primary);
        }
        .sidebar.collapsed ~ .sidebar-toggle {
            left: 20px;
        }

        /* Sidebar Header */
        .sidebar-header {
            padding: 24px;
            border-bottom: 1px solid var(--border);
            display: flex;
            flex-direction: column;
            gap: 16px;
        }

        .header-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        h1 {
            font-size: 1.25rem;
            font-weight: 700;
            background: linear-gradient(135deg, var(--primary), var(--accent));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            letter-spacing: -0.02em;
        }

        /* Theme Toggle */
        .theme-toggle {
            background: none;
            border: none;
            color: var(--text-sub);
            cursor: pointer;
            font-size: 1.2rem;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 8px;
            border-radius: 50%;
            transition: color 0.2s, background 0.2s;
        }
        .theme-toggle:hover {
            color: var(--primary);
            background: rgba(128, 128, 128, 0.1);
        }

        /* Search Bar */
        .search-container {
            position: relative;
            width: 100%;
        }
        .search-input {
            width: 100%;
            padding: 12px 16px 12px 40px;
            border-radius: 12px;
            border: 1px solid var(--border);
            background: var(--bg-element);
            color: var(--text-main);
            font-size: 0.95rem;
            outline: none;
            transition: border-color 0.2s, box-shadow 0.2s;
        }
        .search-input:focus {
            border-color: var(--primary);
            box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
        }
        .search-icon {
            position: absolute;
            left: 12px;
            top: 50%;
            transform: translateY(-50%);
            color: var(--text-sub);
            pointer-events: none;
        }

        /* Sidebar Content Area (Scrollable) */
        .sidebar-content {
            flex-grow: 1;
            overflow-y: auto;
            padding: 24px;
            display: flex;
            flex-direction: column;
            gap: 24px;
        }
        
        /* Custom Scrollbar */
        .sidebar-content::-webkit-scrollbar {
            width: 6px;
        }
        .sidebar-content::-webkit-scrollbar-track {
            background: transparent;
        }
        .sidebar-content::-webkit-scrollbar-thumb {
            background: var(--scrollbar-thumb);
            border-radius: 10px;
        }

        /* Mini Dashboard Cards */
        .stats-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 16px;
        }
        .stat-card {
            background: var(--bg-element);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 16px;
            display: flex;
            flex-direction: column;
            gap: 4px;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        .stat-card:hover {
            transform: translateY(-2px);
            box-shadow: var(--shadow);
            border-color: var(--primary);
        }
        .stat-value {
            font-size: 1.5rem;
            font-weight: 800;
            color: var(--primary);
        }
        .stat-label {
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
            color: var(--text-sub);
            letter-spacing: 0.05em;
        }

        /* Bar Chart */
        .chart-container {
            background: var(--bg-element);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 16px;
        }
        .chart-title {
            font-size: 0.85rem;
            font-weight: 600;
            color: var(--text-main);
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .chart-title::before {
            content: '';
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: var(--accent);
        }
        .bars {
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        .bar-wrapper {
            display: flex;
            flex-direction: column;
            gap: 4px;
        }
        .bar-label {
            display: flex;
            justify-content: space-between;
            font-size: 0.75rem;
            color: var(--text-sub);
        }
        .bar-label-name {
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            max-width: 70%;
        }
        .bar-label-value {
            font-weight: 600;
            color: var(--text-main);
        }
        .bar-track {
            height: 8px;
            background: var(--chart-bar-bg);
            border-radius: 4px;
            overflow: hidden;
        }
        .bar-fill {
            height: 100%;
            background: linear-gradient(90deg, var(--primary), var(--primary-hover));
            border-radius: 4px;
            transition: width 1s ease-out;
        }

        /* Stadium List */
        .stadium-list {
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        .list-header {
            font-size: 0.85rem;
            font-weight: 600;
            color: var(--text-sub);
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 4px;
        }
        .stadium-item {
            background: var(--bg-element);
            border: 1px solid var(--border);
            padding: 12px 16px;
            border-radius: 12px;
            cursor: pointer;
            transition: all 0.2s;
            display: flex;
            flex-direction: column;
            gap: 4px;
            position: relative;
            overflow: hidden;
        }
        .stadium-item:hover {
            border-color: var(--primary);
            transform: translateX(4px);
        }
        .stadium-item.highlight::before {
            content: '';
            position: absolute;
            left: 0;
            top: 0;
            bottom: 0;
            width: 4px;
            background: var(--accent);
        }
        .stadium-name {
            font-size: 0.95rem;
            font-weight: 600;
            color: var(--text-main);
        }
        .stadium-meta {
            font-size: 0.8rem;
            color: var(--text-sub);
            display: flex;
            gap: 12px;
        }

        /* Badge */
        .badge {
            display: inline-block;
            padding: 2px 8px;
            border-radius: 999px;
            font-size: 0.7rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        .badge.football { background: rgba(59, 130, 246, 0.15); color: #3b82f6; }
        .badge.cricket { background: rgba(16, 185, 129, 0.15); color: #10b981; }
        .badge.multi { background: rgba(245, 158, 11, 0.15); color: #f59e0b; }
        
        [data-theme="light"] .badge.football { color: #2563eb; }
        [data-theme="light"] .badge.cricket { color: #059669; }
        [data-theme="light"] .badge.multi { color: #d97706; }

        /* Map Controls */
        .map-controls {
            position: absolute;
            top: 20px;
            right: 20px;
            z-index: 1000;
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        .control-btn {
            background: var(--bg-panel);
            backdrop-filter: var(--glass-blur);
            -webkit-backdrop-filter: var(--glass-blur);
            border: 1px solid var(--border);
            color: var(--text-main);
            width: 44px;
            height: 44px;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            box-shadow: var(--shadow);
            transition: all 0.2s;
        }
        .control-btn:hover {
            border-color: var(--primary);
            color: var(--primary);
        }
        .control-btn.active {
            background: var(--primary);
            color: white;
            border-color: var(--primary);
        }

        /* Radius Tool Overlay */
        .radius-panel {
            position: absolute;
            bottom: 20px;
            right: 20px;
            background: var(--bg-panel);
            backdrop-filter: var(--glass-blur);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 16px;
            z-index: 1000;
            width: 280px;
            box-shadow: var(--shadow);
            display: none;
            flex-direction: column;
            gap: 12px;
        }
        .radius-panel.show {
            display: flex;
        }
        .radius-panel label {
            font-size: 0.85rem;
            font-weight: 600;
            color: var(--text-main);
        }
        .range-slider {
            width: 100%;
            accent-color: var(--primary);
        }

        /* Modal Details */
        .modal-overlay {
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: rgba(0,0,0,0.5);
            backdrop-filter: blur(4px);
            z-index: 2000;
            display: none;
            align-items: center;
            justify-content: center;
            opacity: 0;
            transition: opacity 0.3s;
        }
        .modal-overlay.show {
            display: flex;
            opacity: 1;
        }
        .modal-content {
            background: var(--bg-panel);
            border: 1px solid var(--border);
            border-radius: 24px;
            padding: 32px;
            width: 90%;
            max-width: 500px;
            box-shadow: var(--shadow);
            transform: translateY(20px);
            transition: transform 0.3s;
            position: relative;
        }
        .modal-overlay.show .modal-content {
            transform: translateY(0);
        }
        .modal-close {
            position: absolute;
            top: 24px;
            right: 24px;
            background: var(--bg-element);
            border: 1px solid var(--border);
            color: var(--text-sub);
            width: 32px;
            height: 32px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            transition: all 0.2s;
        }
        .modal-close:hover {
            color: var(--danger);
            border-color: var(--danger);
        }
        .modal-header {
            margin-bottom: 24px;
        }
        .modal-title {
            font-size: 1.5rem;
            font-weight: 800;
            color: var(--text-main);
            margin-bottom: 8px;
        }
        .modal-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 16px;
            margin-bottom: 24px;
        }
        .detail-item {
            display: flex;
            flex-direction: column;
            gap: 4px;
        }
        .detail-label {
            font-size: 0.75rem;
            font-weight: 600;
            color: var(--text-sub);
            text-transform: uppercase;
        }
        .detail-val {
            font-size: 0.95rem;
            font-weight: 500;
            color: var(--text-main);
        }
        .modal-action {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            width: 100%;
            padding: 12px;
            background: var(--primary);
            color: white;
            text-decoration: none;
            border-radius: 12px;
            font-weight: 600;
            transition: background 0.2s;
        }
        .modal-action:hover {
            background: var(--primary-hover);
        }

        /* Leaflet popup customization */
        .leaflet-popup-content-wrapper {
            background: var(--bg-element);
            color: var(--text-main);
            border-radius: 12px;
            border: 1px solid var(--border);
            box-shadow: var(--shadow);
        }
        .leaflet-popup-tip {
            background: var(--bg-element);
        }
        
        /* Legend */
        .legend-panel {
            position: absolute;
            bottom: 20px;
            left: 440px;
            background: var(--bg-panel);
            backdrop-filter: var(--glass-blur);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 16px;
            z-index: 1000;
            display: flex;
            flex-direction: column;
            gap: 8px;
            transition: left 0.4s;
        }
        .sidebar.collapsed ~ .legend-panel {
            left: 20px;
        }
        .legend-title {
            font-size: 0.8rem;
            font-weight: 700;
            text-transform: uppercase;
            color: var(--text-sub);
        }
        .legend-item {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 0.85rem;
            color: var(--text-main);
        }
        .legend-color {
            width: 12px;
            height: 12px;
            border-radius: 50%;
        }

    </style>
</head>
<body>

<div class="app-container">
    <!-- Map Container -->
    <div id="map"></div>

    <!-- Sidebar -->
    <div class="sidebar" id="sidebar">
        <div class="sidebar-header">
            <div class="header-top">
                <h1>Melbourne Stadiums</h1>
                <button class="theme-toggle" id="themeToggle" title="Toggle Theme">
                    <!-- Icon SVG Moon/Sun populated by JS -->
                </button>
            </div>
            <div class="search-container">
                <svg class="search-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>
                <input type="text" class="search-input" id="searchInput" placeholder="Search stadiums by name or type...">
            </div>
        </div>

        <div class="sidebar-content">
            <!-- Mini Dashboard Widgets -->
            <div class="stats-grid">
                <div class="stat-card">
                    <span class="stat-label">Total Stadiums</span>
                    <span class="stat-value" id="totalStadiums">0</span>
                </div>
                <div class="stat-card">
                    <span class="stat-label">Avg Capacity</span>
                    <span class="stat-value" id="avgCapacity">0</span>
                </div>
            </div>

            <!-- Capacity Bar Chart -->
            <div class="chart-container">
                <div class="chart-title">Top 5 by Capacity</div>
                <div class="bars" id="chartBars">
                    <!-- Bars injected by JS -->
                </div>
            </div>

            <!-- Stadium List -->
            <div class="stadium-list-container">
                <div class="list-header">Stadium Directory</div>
                <div class="stadium-list" id="stadiumList">
                    <!-- List items injected by JS -->
                </div>
            </div>
        </div>
    </div>

    <!-- Sidebar Toggle -->
    <button class="sidebar-toggle" id="sidebarToggle" title="Toggle Sidebar">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="15 18 9 12 15 6"></polyline></svg>
    </button>

    <!-- Map Controls (Right Side) -->
    <div class="map-controls">
        <button class="control-btn" id="layerToggle" title="Toggle Satellite View">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"></polygon><line x1="8" y1="2" x2="8" y2="18"></line><line x1="16" y1="6" x2="16" y2="22"></line></svg>
        </button>
        <button class="control-btn" id="radiusToggle" title="Radius Tool">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><circle cx="12" cy="12" r="2"></circle></svg>
        </button>
    </div>

    <!-- Radius Panel -->
    <div class="radius-panel" id="radiusPanel">
        <label for="radiusSlider">Radius: <span id="radiusVal">5</span> km</label>
        <input type="range" id="radiusSlider" class="range-slider" min="1" max="20" value="5" step="1">
        <p style="font-size:0.75rem; color:var(--text-sub);">Click on the map to set center point.</p>
    </div>
    
    <!-- Legend -->
    <div class="legend-panel">
        <div class="legend-title">Stadium Types</div>
        <div class="legend-item">
            <div class="legend-color" style="background:#3b82f6;"></div> Football
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background:#10b981;"></div> Cricket
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background:#f59e0b;"></div> Multi-purpose
        </div>
    </div>

    <!-- Details Modal -->
    <div class="modal-overlay" id="modal">
        <div class="modal-content">
            <button class="modal-close" id="modalClose">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
            </button>
            <div class="modal-header">
                <span class="badge" id="modalBadge">Type</span>
                <h2 class="modal-title" id="modalTitle">Stadium Name</h2>
            </div>
            <div class="modal-grid">
                <div class="detail-item">
                    <span class="detail-label">Capacity</span>
                    <span class="detail-val" id="modalCapacity">0</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">Year Built</span>
                    <span class="detail-val" id="modalYear">YYYY</span>
                </div>
                <div class="detail-item" style="grid-column: span 2;">
                    <span class="detail-label">Address</span>
                    <span class="detail-val" id="modalAddress">Address Details</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">Rank</span>
                    <span class="detail-val" id="modalRank">#0</span>
                </div>
            </div>
            <a href="#" class="modal-action" id="modalLink" target="_blank" rel="noopener">
                Visit Website
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"></path><polyline points="15 3 21 3 21 9"></polyline><line x1="10" y1="14" x2="21" y2="3"></line></svg>
            </a>
        </div>
    </div>
</div>

<script>
    // --------------------------------------------------------
    // 1. DATA PREPARATION
    // --------------------------------------------------------
    
    // Raw GeoJSON Data embedded directly
    const rawGeoJSON = GEOJSON_PLACEHOLDER;

    // Enrichment Logic (Mocking Data for visual completeness)
    const famousStadiums = {
        "Melbourne Cricket Ground": { capacity: 100024, type: "cricket", year: 1853, address: "Brunton Ave, Richmond VIC 3002", rank: 1, link: "https://www.mcg.org.au/" },
        "Marvel Stadium": { capacity: 53359, type: "multi-purpose", year: 2000, address: "740 Bourke St, Docklands VIC 3008", rank: 2, link: "https://marvelstadium.com.au/" },
        "Rod Laver Arena": { capacity: 14820, type: "multi-purpose", year: 1988, address: "200 Batman Ave, Melbourne VIC 3004", rank: 4, link: "https://rodlaverarena.com.au/" },
        "AAMI Park": { capacity: 30050, type: "football", year: 2010, address: "Olympic Blvd, Melbourne VIC 3000", rank: 3, link: "https://aamipark.com.au/" },
        "John Cain Arena": { capacity: 10500, type: "multi-purpose", year: 2000, address: "Olympic Blvd, Melbourne VIC 3004", rank: 5, link: "https://johncainarena.com.au/" },
        "Margaret Court Arena": { capacity: 7500, type: "multi-purpose", year: 1987, address: "Olympic Blvd, Melbourne VIC 3000", rank: 6, link: "https://margaretcourtarena.com.au/" }
    };

    const mockAddresses = ["Main St, Melbourne", "Park Ave, Victoria", "Sports Rd, Melbourne", "Olympic Way, VIC"];
    const mockTypes = ["football", "cricket", "multi-purpose"];

    function enrichData(featureCollection) {
        let currentRank = 7;
        featureCollection.features.forEach((feature, index) => {
            const props = feature.properties;
            const name = props.name || `Stadium ${props.osm_id}`;
            props.name = name; // Ensure it has a name

            if (famousStadiums[name]) {
                Object.assign(props, famousStadiums[name]);
                props.isHighlight = true;
            } else {
                // Generate mock data
                props.capacity = Math.floor(Math.random() * 8000) + 1000;
                props.type = mockTypes[Math.floor(Math.random() * mockTypes.length)];
                props.year = Math.floor(Math.random() * (2020 - 1950 + 1)) + 1950;
                props.address = `${Math.floor(Math.random()*100)+1} ${mockAddresses[Math.floor(Math.random()*mockAddresses.length)]}`;
                props.rank = currentRank++;
                props.link = `https://www.google.com/search?q=${encodeURIComponent(name+' Melbourne')}`;
                props.isHighlight = false;
            }
        });
        return featureCollection;
    }

    const geoData = enrichData(rawGeoJSON);
    
    // --------------------------------------------------------
    // 2. MAP INITIALIZATION
    // --------------------------------------------------------
    const map = L.map('map', {
        zoomControl: false // Move to bottom right
    }).setView([-37.8136, 144.9631], 12);

    L.control.zoom({ position: 'bottomright' }).addTo(map);

    // Layers
    const standardLayer = L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; OpenStreetMap contributors & CARTO',
        subdomains: 'abcd',
        maxZoom: 19
    });

    const satelliteLayer = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
        attribution: 'Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community'
    });

    standardLayer.addTo(map);

    let isSatellite = false;
    document.getElementById('layerToggle').addEventListener('click', (e) => {
        const btn = e.currentTarget;
        if (isSatellite) {
            map.removeLayer(satelliteLayer);
            standardLayer.addTo(map);
            btn.classList.remove('active');
        } else {
            map.removeLayer(standardLayer);
            satelliteLayer.addTo(map);
            btn.classList.add('active');
        }
        isSatellite = !isSatellite;
    });

    // --------------------------------------------------------
    // 3. RENDERING DATA ON MAP
    // --------------------------------------------------------
    let geoJsonLayer;
    const markers = {}; // store reference to layers by id

    function getColor(type) {
        switch(type) {
            case 'football': return '#3b82f6'; // blue
            case 'cricket': return '#10b981'; // green
            case 'multi-purpose': return '#f59e0b'; // amber
            default: return '#64748b'; // slate
        }
    }

    function renderMap(data) {
        if (geoJsonLayer) map.removeLayer(geoJsonLayer);
        
        geoJsonLayer = L.geoJSON(data, {
            style: function(feature) {
                return {
                    color: getColor(feature.properties.type),
                    weight: 2,
                    opacity: 0.8,
                    fillOpacity: 0.4
                };
            },
            onEachFeature: function(feature, layer) {
                markers[feature.properties.osm_id] = layer;
                
                layer.on('mouseover', function(e) {
                    this.setStyle({ fillOpacity: 0.7, weight: 3 });
                });
                layer.on('mouseout', function(e) {
                    geoJsonLayer.resetStyle(this);
                });
                layer.on('click', function(e) {
                    openModal(feature.properties);
                    L.DomEvent.stopPropagation(e);
                });
                
                layer.bindTooltip(`<strong>${feature.properties.name}</strong><br>${feature.properties.type}`);
            }
        }).addTo(map);
        
        // Fit bounds if data exists
        if(data.features.length > 0) {
            map.fitBounds(geoJsonLayer.getBounds());
        }
    }

    renderMap(geoData);

    // --------------------------------------------------------
    // 4. UI LOGIC & DASHBOARD
    // --------------------------------------------------------

    // Calculate Stats
    function updateDashboard(features) {
        const total = features.length;
        document.getElementById('totalStadiums').textContent = total;
        
        if(total > 0) {
            const totalCap = features.reduce((sum, f) => sum + f.properties.capacity, 0);
            document.getElementById('avgCapacity').textContent = Math.round(totalCap / total).toLocaleString();
        } else {
            document.getElementById('avgCapacity').textContent = 0;
        }

        // Top 5 Chart
        const sorted = [...features].sort((a,b) => b.properties.capacity - a.properties.capacity).slice(0, 5);
        const maxCap = sorted.length > 0 ? sorted[0].properties.capacity : 1;
        
        const chartContainer = document.getElementById('chartBars');
        chartContainer.innerHTML = '';
        
        sorted.forEach(f => {
            const p = f.properties;
            const pct = (p.capacity / maxCap) * 100;
            
            const html = `
                <div class="bar-wrapper">
                    <div class="bar-label">
                        <span class="bar-label-name">${p.name}</span>
                        <span class="bar-label-value">${p.capacity.toLocaleString()}</span>
                    </div>
                    <div class="bar-track">
                        <div class="bar-fill" style="width: 0%"></div>
                    </div>
                </div>
            `;
            chartContainer.insertAdjacentHTML('beforeend', html);
        });
        
        // Animate bars
        setTimeout(() => {
            const fills = chartContainer.querySelectorAll('.bar-fill');
            sorted.forEach((f, i) => {
                fills[i].style.width = `${(f.properties.capacity / maxCap) * 100}%`;
            });
        }, 50);

        // Update List
        const listContainer = document.getElementById('stadiumList');
        listContainer.innerHTML = '';
        
        features.forEach(f => {
            const p = f.properties;
            const typeClass = p.type === 'multi-purpose' ? 'multi' : p.type;
            const highlightCls = p.isHighlight ? 'highlight' : '';
            
            const item = document.createElement('div');
            item.className = `stadium-item ${highlightCls}`;
            item.innerHTML = `
                <div class="stadium-name">${p.name}</div>
                <div class="stadium-meta">
                    <span class="badge ${typeClass}">${p.type}</span>
                    <span>Cap: ${p.capacity.toLocaleString()}</span>
                </div>
            `;
            
            item.addEventListener('click', () => {
                const layer = markers[p.osm_id];
                if(layer) {
                    map.fitBounds(layer.getBounds(), { padding: [50, 50], maxZoom: 15 });
                    openModal(p);
                }
                
                // On mobile, maybe close sidebar
                if(window.innerWidth < 768) {
                    document.getElementById('sidebar').classList.add('collapsed');
                }
            });
            listContainer.appendChild(item);
        });
    }

    updateDashboard(geoData.features);

    // Search Feature
    document.getElementById('searchInput').addEventListener('input', (e) => {
        const val = e.target.value.toLowerCase();
        const filtered = geoData.features.filter(f => {
            const p = f.properties;
            return p.name.toLowerCase().includes(val) || p.type.toLowerCase().includes(val);
        });
        
        const filteredData = { type: 'FeatureCollection', features: filtered };
        renderMap(filteredData);
        updateDashboard(filtered);
    });

    // --------------------------------------------------------
    // 5. INTERACTIONS (Modal, Sidebar, Radius)
    // --------------------------------------------------------
    
    // Sidebar Toggle
    document.getElementById('sidebarToggle').addEventListener('click', () => {
        const sidebar = document.getElementById('sidebar');
        sidebar.classList.toggle('collapsed');
        const icon = sidebar.classList.contains('collapsed') 
            ? '<polyline points="9 18 15 12 9 6"></polyline>' 
            : '<polyline points="15 18 9 12 15 6"></polyline>';
        document.getElementById('sidebarToggle').innerHTML = `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${icon}</svg>`;
    });

    // Theme Toggle
    const themeBtn = document.getElementById('themeToggle');
    const htmlEl = document.documentElement;
    
    function updateThemeIcon() {
        const isDark = htmlEl.getAttribute('data-theme') === 'dark';
        themeBtn.innerHTML = isDark 
            ? '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="5"></circle><line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line><line x1="1" y1="12" x2="3" y2="12"></line><line x1="21" y1="12" x2="23" y2="12"></line><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line></svg>'
            : '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path></svg>';
    }
    updateThemeIcon();

    themeBtn.addEventListener('click', () => {
        const current = htmlEl.getAttribute('data-theme');
        const next = current === 'dark' ? 'light' : 'dark';
        htmlEl.setAttribute('data-theme', next);
        updateThemeIcon();
    });

    // Modal Details
    const modal = document.getElementById('modal');
    document.getElementById('modalClose').addEventListener('click', () => {
        modal.classList.remove('show');
    });
    
    // Close on click outside
    modal.addEventListener('click', (e) => {
        if(e.target === modal) modal.classList.remove('show');
    });

    function openModal(props) {
        document.getElementById('modalTitle').textContent = props.name;
        document.getElementById('modalCapacity').textContent = props.capacity.toLocaleString();
        document.getElementById('modalYear').textContent = props.year;
        document.getElementById('modalAddress').textContent = props.address;
        document.getElementById('modalRank').textContent = `#${props.rank}`;
        
        const badge = document.getElementById('modalBadge');
        badge.textContent = props.type;
        badge.className = `badge ${props.type === 'multi-purpose' ? 'multi' : props.type}`;
        
        document.getElementById('modalLink').href = props.link;
        modal.classList.add('show');
    }

    // Radius Tool
    let radiusMode = false;
    let radiusCircle = null;
    let radiusCenter = null;
    
    const radiusBtn = document.getElementById('radiusToggle');
    const radiusPanel = document.getElementById('radiusPanel');
    const radiusSlider = document.getElementById('radiusSlider');
    const radiusVal = document.getElementById('radiusVal');

    radiusBtn.addEventListener('click', () => {
        radiusMode = !radiusMode;
        if(radiusMode) {
            radiusBtn.classList.add('active');
            radiusPanel.classList.add('show');
            document.getElementById('map').style.cursor = 'crosshair';
        } else {
            radiusBtn.classList.remove('active');
            radiusPanel.classList.remove('show');
            document.getElementById('map').style.cursor = '';
            if(radiusCircle) {
                map.removeLayer(radiusCircle);
                radiusCircle = null;
            }
            // Reset filters
            document.getElementById('searchInput').value = '';
            renderMap(geoData);
            updateDashboard(geoData.features);
        }
    });

    radiusSlider.addEventListener('input', (e) => {
        const km = e.target.value;
        radiusVal.textContent = km;
        if(radiusCircle && radiusCenter) {
            radiusCircle.setRadius(km * 1000);
            filterByRadius(radiusCenter, km);
        }
    });

    map.on('click', (e) => {
        if(!radiusMode) return;
        radiusCenter = e.latlng;
        const km = parseFloat(radiusSlider.value);
        
        if(radiusCircle) {
            radiusCircle.setLatLng(radiusCenter);
            radiusCircle.setRadius(km * 1000);
        } else {
            radiusCircle = L.circle(radiusCenter, {
                radius: km * 1000,
                color: 'var(--primary)',
                fillColor: 'var(--primary)',
                fillOpacity: 0.1,
                weight: 2
            }).addTo(map);
        }
        
        filterByRadius(radiusCenter, km);
    });

    // Haversine formula for distance
    function getDistance(lat1, lon1, lat2, lon2) {
        const R = 6371; // km
        const dLat = (lat2 - lat1) * Math.PI / 180;
        const dLon = (lon2 - lon1) * Math.PI / 180;
        const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
                  Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
                  Math.sin(dLon/2) * Math.sin(dLon/2);
        const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
        return R * c;
    }

    function filterByRadius(center, radiusKm) {
        const filtered = geoData.features.filter(f => {
            // Use the first coordinate of the first polygon ring for simplicity as the center point
            const coords = f.geometry.coordinates[0][0];
            const dist = getDistance(center.lat, center.lng, coords[1], coords[0]);
            return dist <= radiusKm;
        });
        
        const filteredData = { type: 'FeatureCollection', features: filtered };
        renderMap(filteredData);
        updateDashboard(filtered);
    }

</script>
</body>
</html>'''

with open('STADIUM_MELBOURNE.geojson', 'r', encoding='utf-8') as f:
    geojson_data = f.read()

final_html = html_template.replace('GEOJSON_PLACEHOLDER', geojson_data)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(final_html)

print('Success')
