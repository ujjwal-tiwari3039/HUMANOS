import React, { useEffect, useRef, useState } from 'react';
import { Share2, Sliders, Eye, RefreshCw } from 'lucide-react';

export default function SocialNetworkGraph({ networkData, selectedAgentId, onSelectAgent }) {
  const canvasRef = useRef(null);
  const [filterThreshold, setFilterThreshold] = useState(0.15);
  const [edgeMode, setEdgeMode] = useState('all'); // 'all', 'friendship', 'rivalry', 'trust'
  const [hoveredNode, setHoveredNode] = useState(null);

  const simulationRef = useRef({
    nodes: [],
    edges: [],
    draggingNode: null,
    animFrame: null,
  });

  const nodes = networkData?.nodes || [];
  const edges = networkData?.edges || [];
  const groups = networkData?.groups || [];

  // Initialize or update force physics simulation
  useEffect(() => {
    if (!canvasRef.current || nodes.length === 0) return;

    const canvas = canvasRef.current;
    const width = canvas.width;
    const height = canvas.height;

    // Build node map preserving positions if previously existing
    const prevNodeMap = new Map(simulationRef.current.nodes.map((n) => [n.id, n]));

    const simNodes = nodes.map((n, i) => {
      const prev = prevNodeMap.get(n.id);
      const angle = (i / nodes.length) * Math.PI * 2;
      const radius = Math.min(width, height) * 0.35;
      return {
        ...n,
        x: prev ? prev.x : width / 2 + Math.cos(angle) * radius + (Math.random() - 0.5) * 20,
        y: prev ? prev.y : height / 2 + Math.sin(angle) * radius + (Math.random() - 0.5) * 20,
        vx: 0,
        vy: 0,
        radius: 12 + Math.min(10, (n.wealth || 10) * 0.25),
      };
    });

    // Filter edges
    const filteredEdges = edges
      .filter((e) => {
        if (edgeMode === 'friendship') return e.friendship > filterThreshold;
        if (edgeMode === 'rivalry') return e.rivalry > filterThreshold;
        if (edgeMode === 'trust') return e.trust > filterThreshold;
        return (
          Math.abs(e.trust) >= filterThreshold ||
          Math.abs(e.friendship) >= filterThreshold ||
          e.rivalry >= filterThreshold
        );
      })
      .map((e) => ({
        ...e,
        sourceNode: simNodes.find((n) => n.id === e.source),
        targetNode: simNodes.find((n) => n.id === e.target),
      }))
      .filter((e) => e.sourceNode && e.targetNode);

    simulationRef.current.nodes = simNodes;
    simulationRef.current.edges = filteredEdges;

    // Simulation loop
    let running = true;

    const tick = () => {
      const nodesArr = simulationRef.current.nodes;
      const edgesArr = simulationRef.current.edges;

      // 1. Spring forces along edges
      edgesArr.forEach((e) => {
        const dx = e.targetNode.x - e.sourceNode.x;
        const dy = e.targetNode.y - e.sourceNode.y;
        const dist = Math.sqrt(dx * dx + dy * dy) || 1;
        const targetDist = 90;
        const force = (dist - targetDist) * 0.008 * (e.weight || 0.5);

        const fx = (dx / dist) * force;
        const fy = (dy / dist) * force;

        if (simulationRef.current.draggingNode !== e.sourceNode) {
          e.sourceNode.vx += fx;
          e.sourceNode.vy += fy;
        }
        if (simulationRef.current.draggingNode !== e.targetNode) {
          e.targetNode.vx -= fx;
          e.targetNode.vy -= fy;
        }
      });

      // 2. Repulsion between all node pairs
      for (let i = 0; i < nodesArr.length; i++) {
        for (let j = i + 1; j < nodesArr.length; j++) {
          const n1 = nodesArr[i];
          const n2 = nodesArr[j];
          const dx = n2.x - n1.x;
          const dy = n2.y - n1.y;
          const distSq = dx * dx + dy * dy || 1;
          const dist = Math.sqrt(distSq);

          if (dist < 180) {
            const rep = 800 / (distSq + 100);
            const rx = (dx / dist) * rep;
            const ry = (dy / dist) * rep;

            if (simulationRef.current.draggingNode !== n1) {
              n1.vx -= rx;
              n1.vy -= ry;
            }
            if (simulationRef.current.draggingNode !== n2) {
              n2.vx += rx;
              n2.vy += ry;
            }
          }
        }
      }

      // 3. Center gravity force
      const cx = width / 2;
      const cy = height / 2;
      nodesArr.forEach((n) => {
        if (simulationRef.current.draggingNode === n) return;
        n.vx += (cx - n.x) * 0.002;
        n.vy += (cy - n.y) * 0.002;

        // Damping velocity
        n.vx *= 0.88;
        n.vy *= 0.88;

        n.x += n.vx;
        n.y += n.vy;

        // Keep within bounds
        n.x = Math.max(25, Math.min(width - 25, n.x));
        n.y = Math.max(25, Math.min(height - 25, n.y));
      });

      // 4. Render
      const ctx = canvas.getContext('2d');
      ctx.clearRect(0, 0, width, height);

      // Render Edges
      edgesArr.forEach((e) => {
        ctx.beginPath();
        ctx.moveTo(e.sourceNode.x, e.sourceNode.y);
        ctx.lineTo(e.targetNode.x, e.targetNode.y);

        let strokeStyle = 'rgba(56, 189, 248, 0.25)'; // Trust / Default Cyan
        let lineWidth = Math.max(1, (e.weight || 0.3) * 3);

        if (e.friendship > 0.2) {
          strokeStyle = `rgba(52, 211, 153, ${Math.min(0.85, 0.25 + e.friendship * 0.6)})`; // Green
        } else if (e.rivalry > 0.2) {
          strokeStyle = `rgba(244, 63, 94, ${Math.min(0.85, 0.25 + e.rivalry * 0.6)})`; // Red
          lineWidth = Math.max(1.5, e.rivalry * 3.5);
        } else if (e.trust < -0.1) {
          strokeStyle = 'rgba(251, 146, 60, 0.5)'; // Orange
        }

        ctx.strokeStyle = strokeStyle;
        ctx.lineWidth = lineWidth;
        ctx.stroke();
      });

      // Render Nodes
      nodesArr.forEach((n) => {
        const isSelected = n.id === selectedAgentId;
        const isHovered = hoveredNode && hoveredNode.id === n.id;

        ctx.beginPath();
        ctx.arc(n.x, n.y, n.radius + (isSelected ? 3 : 0), 0, Math.PI * 2);

        // Fill color by happiness / state
        let fill = '#06b6d4'; // Cyan
        if (n.happiness > 0.65) fill = '#10b981'; // Emerald
        else if (n.stress > 0.5) fill = '#f59e0b'; // Amber
        if (!n.is_alive) fill = '#475569'; // Gray

        ctx.fillStyle = fill;
        ctx.fill();

        // Border ring
        ctx.strokeStyle = isSelected ? '#ffffff' : isHovered ? '#38bdf8' : '#0f172a';
        ctx.lineWidth = isSelected ? 3 : 2;
        ctx.stroke();

        // Node label
        ctx.font = isSelected ? 'bold 11px Inter, sans-serif' : '10px Inter, sans-serif';
        ctx.fillStyle = isSelected ? '#ffffff' : '#cbd5e1';
        ctx.textAlign = 'center';
        ctx.fillText(n.name.split(' ')[0], n.x, n.y + n.radius + 12);
      });

      if (running) {
        simulationRef.current.animFrame = requestAnimationFrame(tick);
      }
    };

    tick();

    return () => {
      running = false;
      if (simulationRef.current.animFrame) {
        cancelAnimationFrame(simulationRef.current.animFrame);
      }
    };
  }, [nodes, edges, filterThreshold, edgeMode, selectedAgentId, hoveredNode]);

  // Mouse Interaction handlers
  const handleMouseDown = (e) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    const clicked = simulationRef.current.nodes.find((n) => {
      const dx = n.x - x;
      const dy = n.y - y;
      return Math.sqrt(dx * dx + dy * dy) <= n.radius + 4;
    });

    if (clicked) {
      simulationRef.current.draggingNode = clicked;
      onSelectAgent(clicked.id);
    }
  };

  const handleMouseMove = (e) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    if (simulationRef.current.draggingNode) {
      simulationRef.current.draggingNode.x = x;
      simulationRef.current.draggingNode.y = y;
    } else {
      const hover = simulationRef.current.nodes.find((n) => {
        const dx = n.x - x;
        const dy = n.y - y;
        return Math.sqrt(dx * dx + dy * dy) <= n.radius + 4;
      });
      setHoveredNode(hover || null);
    }
  };

  const handleMouseUp = () => {
    simulationRef.current.draggingNode = null;
  };

  return (
    <div className="glass-panel rounded-2xl p-5 border border-slate-800 space-y-4 shadow-xl">
      {/* Header & Controls */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-sm font-bold text-white flex items-center gap-2">
            <Share2 className="w-4 h-4 text-cyan-400" />
            Emergent Social Relationship Graph
          </h2>
          <p className="text-xs text-slate-400">
            Green = Friendship/Altruism, Red = Rivalry/Theft, Cyan = Trust/Commerce
          </p>
        </div>

        {/* Filter Controls */}
        <div className="flex items-center gap-2 text-xs">
          {['all', 'friendship', 'rivalry', 'trust'].map((mode) => (
            <button
              key={mode}
              onClick={() => setEdgeMode(mode)}
              className={`px-2.5 py-1 rounded-lg capitalize font-medium transition-all ${
                edgeMode === mode
                  ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/40'
                  : 'bg-slate-800 text-slate-400 hover:text-slate-200 border border-slate-700/60'
              }`}
            >
              {mode}
            </button>
          ))}
        </div>
      </div>

      {/* Canvas container */}
      <div className="relative w-full h-[480px] bg-slate-950/90 rounded-xl border border-slate-800 overflow-hidden">
        <canvas
          ref={canvasRef}
          width={720}
          height={480}
          onMouseDown={handleMouseDown}
          onMouseMove={handleMouseMove}
          onMouseUp={handleMouseUp}
          onMouseLeave={handleMouseUp}
          className="w-full h-full cursor-grab active:cursor-grabbing"
        />

        {/* Hover Tooltip */}
        {hoveredNode && (
          <div
            className="absolute z-20 pointer-events-none glass-panel p-2.5 rounded-lg border border-slate-700 text-xs shadow-xl space-y-1"
            style={{
              left: Math.min(520, hoveredNode.x + 15),
              top: Math.min(380, hoveredNode.y + 15),
            }}
          >
            <div className="font-bold text-white flex items-center gap-1.5">
              <span>{hoveredNode.name}</span>
              <span className="text-[10px] text-cyan-400 font-mono">({hoveredNode.occupation})</span>
            </div>
            <div className="text-slate-300 text-[11px] flex gap-3 font-mono">
              <span>😊 {Math.round(hoveredNode.happiness * 100)}%</span>
              <span>⚡ {Math.round((1 - hoveredNode.stress) * 100)}%</span>
              <span>💰 {hoveredNode.wealth}🪙</span>
            </div>
            <div className="text-[10px] text-slate-400">Click to inspect memory & needs</div>
          </div>
        )}

        {/* Detected Social Communities summary */}
        <div className="absolute bottom-3 left-3 flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900/85 backdrop-blur-sm border border-slate-800 text-xs text-slate-300 font-mono">
          <Eye className="w-3.5 h-3.5 text-cyan-400" />
          <span>{groups.length} Detected Social Clusters</span>
        </div>
      </div>
    </div>
  );
}
