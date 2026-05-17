import React, { useState, useEffect } from 'react'
import MapView from './MapView'

const COLORS = ['#ef4444','#f59e0b','#22c55e','#3b82f6','#a78bfa','#ec4899','#14b8a6','#eab308']
const COLOR_NAMES = { '#ef4444':'红','#f59e0b':'橙','#22c55e':'绿','#3b82f6':'蓝','#a78bfa':'紫','#ec4899':'粉','#14b8a6':'青','#eab308':'黄' }

// 怪物类型配置
const MONSTER_TYPES = {
  '瓶': { color: '#3b82f6', label: '瓶' },
  '桶': { color: '#a78bfa', label: '桶' },
  '桌': { color: '#f59e0b', label: '桌' },
  '椅': { color: '#22c55e', label: '椅' },
  '鱼': { color: '#ef4444', label: '鱼' },
  '刀': { color: '#ec4899', label: '刀' },
  '纸': { color: '#14b8a6', label: '纸' },
  '波普': { color: '#eab308', label: '波普' },
  '贩': { color: '#f97316', label: '贩' },
  '17': { color: '#6b7280', label: '17' }
}

export default function App() {
  const [markers, setMarkers] = useState(() => {
    try { return JSON.parse(localStorage.getItem('nte-markers') || '[]') }
    catch { return [] }
  })
  const [pendingPos, setPendingPos] = useState(null)
  const [newColor, setNewColor] = useState(COLORS[0])
  const [newTip, setNewTip] = useState('')
  const [editingId, setEditingId] = useState(null)
  const [filterColor, setFilterColor] = useState(null)
  const [flyTo, setFlyTo] = useState(null)
  const [waypoints, setWaypoints] = useState([])
  const [showWaypoints, setShowWaypoints] = useState(true)
  const [showPhoneBooths, setShowPhoneBooths] = useState(true)
  const [showTowers, setShowTowers] = useState(true)
  
  // 怪物标记相关
  const [monsterMarkers, setMonsterMarkers] = useState([])
  const [showMonsters, setShowMonsters] = useState(true)
  const [filterMonsterType, setFilterMonsterType] = useState(null)

  // 加载传送点数据
  useEffect(() => {
    fetch('/assets/waypoints.json')
      .then(r => r.json())
      .then(data => setWaypoints(data))
      .catch(err => console.error('Failed to load waypoints:', err))
  }, [])

  // 加载怪物标记数据
  useEffect(() => {
    fetch('/assets/monster-markers.json')
      .then(r => r.json())
      .then(data => {
        // 转换为地图标记格式
        const formatted = data.map((m, i) => ({
          id: `monster-${i}`,
          lat: m.y_percent,  // 百分比坐标
          lng: m.x_percent,
          color: m.color,
          tip: m.label || `点位${m.index}`,
          type: 'monster',
          monsterType: m.type,
          count: 1
        }))
        setMonsterMarkers(formatted)
      })
      .catch(err => console.error('Failed to load monster markers:', err))
  }, [])

  const filteredMarkers = filterColor ? markers.filter(m => m.color === filterColor) : markers
  const filteredWaypoints = waypoints.filter(w => {
    if (w.type === 'phone-booth' && !showPhoneBooths) return false
    if (w.type === 'taxi' && !showWaypoints) return false
    if (w.type === 'tower' && !showTowers) return false
    return true
  })
  
  // 筛选怪物标记
  const filteredMonsterMarkers = monsterMarkers.filter(m => {
    if (!showMonsters) return false
    if (filterMonsterType && m.monsterType !== filterMonsterType) return false
    return true
  })

  // 快捷键
  useEffect(() => {
    const handler = (e) => {
      if (e.key === 'Escape') {
        if (pendingPos) setPendingPos(null)
        else if (editingId) setEditingId(null)
      }
    }
    document.addEventListener('keydown', handler)
    return () => document.removeEventListener('keydown', handler)
  }, [pendingPos, editingId])

  const save = (list) => {
    setMarkers(list)
    localStorage.setItem('nte-markers', JSON.stringify(list))
  }

  const handleMapRightClick = ({ latlng, screenX, screenY }) => {
    setPendingPos({ lat: latlng.lat, lng: latlng.lng, screenX, screenY })
    setNewTip('')
    setNewColor(COLORS[0])
  }

  const handleConfirmAdd = () => {
    if (!pendingPos) return
    save([...markers, { id: Date.now(), lat: pendingPos.lat, lng: pendingPos.lng, color: newColor, tip: newTip }])
    setPendingPos(null)
    setNewTip('')
  }

  const handleCancelAdd = () => setPendingPos(null)

  const handleDelete = (id) => save(markers.filter(m => m.id !== id))
  const handleUpdate = (id, patch) => save(markers.map(m => m.id === id ? { ...m, ...patch } : m))
  const handleClear = () => {
    if (filterColor) {
      save(markers.filter(m => m.color !== filterColor))
    } else {
      save([])
    }
  }
  const handleLocate = (m) => setFlyTo({ lat: m.lat, lng: m.lng, id: Date.now() })

  return (
    <div style={{ display: 'flex', height: '100%' }}>
      {/* 添加确认浮动面板 */}
      {pendingPos && (
        <div style={{
          position: 'fixed', left: Math.min(pendingPos.screenX, window.innerWidth - 220), top: Math.min(pendingPos.screenY, window.innerHeight - 180),
          zIndex: 9998, width: 200, padding: 10, background: '#0f3460', borderRadius: 8,
          border: '1px solid #3b82f6', boxShadow: '0 4px 16px rgba(0,0,0,.6)', color: '#e2e8f0'
        }}
          onClick={e => e.stopPropagation()}>
          <div style={{ marginBottom: 8, fontSize: 13, fontWeight: 600 }}>
            新标记 · ({pendingPos.lat.toFixed(0)}, {pendingPos.lng.toFixed(0)})
          </div>
          <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap', marginBottom: 8 }}>
            {COLORS.map(c => (
              <div key={c} onClick={() => setNewColor(c)}
                style={{ width: 22, height: 22, borderRadius: '50%', background: c, cursor: 'pointer',
                  border: c === newColor ? '2px solid #fff' : '2px solid transparent' }} />
            ))}
          </div>
          <input value={newTip} onChange={e => setNewTip(e.target.value)} placeholder="提示信息" autoFocus
            style={{ width: '100%', padding: '4px 8px', borderRadius: 4, border: 'none', background: '#1a1a2e', color: '#e2e8f0', marginBottom: 8, fontSize: 13 }}
            onKeyDown={e => e.key === 'Enter' && handleConfirmAdd()} />
          <div style={{ display: 'flex', gap: 6 }}>
            <button onClick={handleConfirmAdd}
              style={{ flex: 1, padding: '6px 0', borderRadius: 4, border: 'none', cursor: 'pointer', background: '#22c55e', color: '#fff', fontWeight: 600 }}>
              确认添加
            </button>
            <button onClick={handleCancelAdd}
              style={{ flex: 1, padding: '6px 0', borderRadius: 4, border: 'none', cursor: 'pointer', background: '#475569', color: '#fff' }}>
              取消
            </button>
          </div>
        </div>
      )}

      {/* 侧栏 */}
      <div style={{ width: 280, background: '#16213e', color: '#e2e8f0', padding: 12, overflowY: 'auto', flexShrink: 0 }}>
        <h3 style={{ marginBottom: 12 }}>异环地图标记</h3>
        
        {/* 怪物标记控制 */}
        <div style={{ marginBottom: 12, padding: 10, background: '#1e3a5f', borderRadius: 8, border: '1px solid #3b82f6' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
            <span style={{ fontSize: 13, fontWeight: 600 }}>🎯 怪物点位</span>
            <button onClick={() => setShowMonsters(!showMonsters)}
              style={{ fontSize: 11, padding: '2px 8px', borderRadius: 10, border: 'none', cursor: 'pointer',
                background: showMonsters ? '#22c55e' : '#475569', color: '#fff' }}>
              {showMonsters ? '显示中' : '已隐藏'}
            </button>
            <button onClick={() => setFlyTo({ lat: 50, lng: 50, id: Date.now(), zoom: 0 })}
              style={{ fontSize: 11, padding: '2px 8px', borderRadius: 10, border: 'none', cursor: 'pointer',
                background: '#3b82f6', color: '#fff' }}>
              全图
            </button>
          </div>
          <div style={{ fontSize: 11, color: '#94a3b8', marginBottom: 8 }}>
            共 {monsterMarkers.length} 个怪物点位
          </div>
          <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap' }}>
            {Object.entries(MONSTER_TYPES).map(([type, config]) => {
              const count = monsterMarkers.filter(m => m.monsterType === type).length
              return (
                <button key={type} onClick={() => setFilterMonsterType(filterMonsterType === type ? null : type)}
                  style={{ padding: '2px 8px', borderRadius: 10, border: 'none', cursor: 'pointer', fontSize: 11,
                    display: 'flex', alignItems: 'center', gap: 4,
                    background: filterMonsterType === type ? config.color : '#0f3460',
                    color: filterMonsterType === type ? '#fff' : '#e2e8f0' }}>
                  <span style={{ width: 8, height: 8, borderRadius: '50%', background: config.color }} />
                  {type} ({count})
                </button>
              )
            })}
            {filterMonsterType && (
              <button onClick={() => setFilterMonsterType(null)}
                style={{ padding: '2px 8px', borderRadius: 10, border: 'none', cursor: 'pointer', fontSize: 11,
                  background: '#475569', color: '#e2e8f0' }}>
                清除筛选
              </button>
            )}
          </div>
        </div>

        {/* 传送点控制 */}
        <div style={{ marginBottom: 12, padding: 10, background: '#0f3460', borderRadius: 8 }}>
          <div style={{ fontSize: 12, color: '#94a3b8', marginBottom: 6 }}>传送点显示</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
            <label style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 12, cursor: 'pointer' }}>
              <input type="checkbox" checked={showWaypoints} onChange={() => setShowWaypoints(!showWaypoints)} />
              <span style={{ width: 10, height: 10, borderRadius: '50%', background: '#eab308' }} />
              快速旅行 ({waypoints.filter(w => w.type === 'taxi').length})
            </label>
            <label style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 12, cursor: 'pointer' }}>
              <input type="checkbox" checked={showPhoneBooths} onChange={() => setShowPhoneBooths(!showPhoneBooths)} />
              <span style={{ width: 10, height: 10, borderRadius: '50%', background: '#06b6d4' }} />
              电话亭 ({waypoints.filter(w => w.type === 'phone-booth').length})
            </label>
            <label style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 12, cursor: 'pointer' }}>
              <input type="checkbox" checked={showTowers} onChange={() => setShowTowers(!showTowers)} />
              <span style={{ width: 10, height: 10, borderRadius: '50%', background: '#f59e0b' }} />
              维特海默塔 ({waypoints.filter(w => w.type === 'tower').length})
            </label>
          </div>
        </div>
        
        {/* 颜色筛选 */}
        <div style={{ marginBottom: 12, padding: 10, background: '#0f3460', borderRadius: 8 }}>
          <div style={{ fontSize: 12, color: '#94a3b8', marginBottom: 6 }}>按颜色筛选</div>
          <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap', alignItems: 'center' }}>
            <button onClick={() => setFilterColor(null)}
              style={{ padding: '2px 8px', borderRadius: 10, border: 'none', cursor: 'pointer', fontSize: 11,
                background: filterColor === null ? '#475569' : '#1a1a2e', color: '#e2e8f0' }}>
              全部 ({markers.length})
            </button>
            {COLORS.map(c => {
              const count = markers.filter(m => m.color === c).length
              if (count === 0) return null
              return (
                <button key={c} onClick={() => setFilterColor(filterColor === c ? null : c)}
                  style={{ padding: '2px 8px', borderRadius: 10, border: 'none', cursor: 'pointer', fontSize: 11, display: 'flex', alignItems: 'center', gap: 4,
                    background: filterColor === c ? c : '#1a1a2e', color: filterColor === c ? '#fff' : '#e2e8f0' }}>
                  <span style={{ width: 8, height: 8, borderRadius: '50%', background: c, flexShrink: 0 }} />
                  {count}
                </button>
              )
            })}
          </div>
        </div>

        {/* 提示 */}
        {!pendingPos && (
          <div style={{ marginBottom: 16, fontSize: 12, color: '#64748b', lineHeight: 1.6 }}>
            右键地图 → 添加标记<br/>
            右键标记 → 删除标记
          </div>
        )}

        {/* 标记列表 */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 6 }}>
          <span style={{ fontSize: 13, color: '#94a3b8' }}>
            {filterColor ? `${COLOR_NAMES[filterColor]}色 ${filteredMarkers.length} 个` : `已标记 ${markers.length} 个点`}
          </span>
          {filteredMarkers.length > 0 && (
            <button onClick={handleClear} style={{ fontSize: 11, color: '#f87171', background: 'none', border: 'none', cursor: 'pointer' }}>
              清除{filterColor ? COLOR_NAMES[filterColor] + '色' : '全部'}
            </button>
          )}
        </div>
        {filteredMarkers.map(m => (
          <div key={m.id} style={{ padding: 8, marginBottom: 6, background: '#0f3460', borderRadius: 6, fontSize: 13, cursor: 'pointer' }}
            onClick={() => handleLocate(m)}>
            {editingId === m.id ? (
              <>
                <div style={{ display: 'flex', gap: 4, marginBottom: 6 }}>
                  {COLORS.map(c => (
                    <div key={c} onClick={() => handleUpdate(m.id, { color: c })}
                      style={{ width: 18, height: 18, borderRadius: '50%', background: c, cursor: 'pointer',
                        border: c === m.color ? '2px solid #fff' : '2px solid transparent' }} />
                  ))}
                </div>
                <input defaultValue={m.tip} onBlur={e => handleUpdate(m.id, { tip: e.target.value })}
                  style={{ width: '100%', padding: '3px 6px', borderRadius: 4, border: 'none', background: '#1a1a2e', color: '#e2e8f0', fontSize: 12 }} />
                <button onClick={() => setEditingId(null)} style={{ marginTop: 4, fontSize: 11, color: '#94a3b8', background: 'none', border: 'none', cursor: 'pointer' }}>完成</button>
              </>
            ) : (
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <div style={{ width: 14, height: 14, borderRadius: '50%', background: m.color, flexShrink: 0 }} />
                <span style={{ flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                  {m.tip || `(${m.lat.toFixed(1)}, ${m.lng.toFixed(1)})`}
                </span>
                <span style={{ display: 'flex', gap: 4 }}>
                  <button onClick={() => setEditingId(m.id)} style={{ color: '#60a5fa', background: 'none', border: 'none', cursor: 'pointer', fontSize: 12 }}>编辑</button>
                  <button onClick={() => handleDelete(m.id)} style={{ color: '#f87171', background: 'none', border: 'none', cursor: 'pointer', fontSize: 12 }}>删除</button>
                </span>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* 地图 */}
      <div style={{ flex: 1 }}>
        <MapView markers={filteredMarkers} waypoints={filteredWaypoints} monsterMarkers={filteredMonsterMarkers} onAdd={handleMapRightClick} onDelete={handleDelete} flyTo={flyTo} />
      </div>
    </div>
  )
}
