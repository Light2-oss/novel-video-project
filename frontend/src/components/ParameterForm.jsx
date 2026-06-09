function ParameterForm({ value, onChange }) {
  const handleChange = (key, newValue) => {
    onChange({ ...value, [key]: newValue })
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
      {/* Segment Length */}
      <div>
        <label className="block text-sm font-medium mb-2 text-gray-300">
          每段字数: {value.segmentLength}
        </label>
        <input
          type="range"
          min="50"
          max="500"
          step="10"
          value={value.segmentLength}
          onChange={(e) => handleChange('segmentLength', parseInt(e.target.value))}
        />
        <div className="flex justify-between text-xs text-gray-500 mt-1">
          <span>50</span>
          <span>500</span>
        </div>
      </div>

      {/* Speed */}
      <div>
        <label className="block text-sm font-medium mb-2 text-gray-300">
          语速: {value.speed}x
        </label>
        <input
          type="range"
          min="0.5"
          max="2"
          step="0.1"
          value={value.speed}
          onChange={(e) => handleChange('speed', parseFloat(e.target.value))}
        />
        <div className="flex justify-between text-xs text-gray-500 mt-1">
          <span>0.5x</span>
          <span>2x</span>
        </div>
      </div>

      {/* Volume */}
      <div>
        <label className="block text-sm font-medium mb-2 text-gray-300">
          音量: {value.volume}%
        </label>
        <input
          type="range"
          min="0"
          max="100"
          step="5"
          value={value.volume}
          onChange={(e) => handleChange('volume', parseInt(e.target.value))}
        />
        <div className="flex justify-between text-xs text-gray-500 mt-1">
          <span>0%</span>
          <span>100%</span>
        </div>
      </div>

      {/* Image Style */}
      <div>
        <label className="block text-sm font-medium mb-2 text-gray-300">背景图风格</label>
        <select
          value={value.imageStyle}
          onChange={(e) => handleChange('imageStyle', e.target.value)}
          className="w-full"
        >
          <option value="唯美插画">唯美插画</option>
          <option value="水墨山水">水墨山水</option>
          <option value="现代简约">现代简约</option>
          <option value="赛博朋克">赛博朋克</option>
        </select>
      </div>

      {/* Voice Type */}
      <div>
        <label className="block text-sm font-medium mb-2 text-gray-300">语音类型</label>
        <select
          value={value.voiceType}
          onChange={(e) => handleChange('voiceType', e.target.value)}
          className="w-full"
        >
          <option value="女声温柔">女声温柔</option>
          <option value="男声磁性">男声磁性</option>
          <option value="童声可爱">童声可爱</option>
        </select>
      </div>

      {/* Background Music */}
      <div>
        <label className="block text-sm font-medium mb-2 text-gray-300">背景音乐</label>
        <select
          value={value.bgMusic}
          onChange={(e) => handleChange('bgMusic', e.target.value)}
          className="w-full"
        >
          <option value="轻音乐">轻音乐</option>
          <option value="无">无</option>
          <option value="流行">流行</option>
          <option value="古典">古典</option>
        </select>
      </div>

      {/* Resolution */}
      <div>
        <label className="block text-sm font-medium mb-2 text-gray-300">视频分辨率</label>
        <select
          value={value.resolution}
          onChange={(e) => handleChange('resolution', e.target.value)}
          className="w-full"
        >
          <option value="720p">720p</option>
          <option value="1080p">1080p</option>
          <option value="4K">4K</option>
        </select>
      </div>
    </div>
  )
}

export default ParameterForm
